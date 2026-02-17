from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models.db_models import Base
import os

# Database Setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./prompt_opt.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="PromptOpt API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to PromptOpt API"}

from app.core.token_utils import count_tokens
from app.core.llm_client import llm_client
from app.core.variant_generator import variant_generator
from app.core.evaluator import evaluator
from app.models.db_models import Session as DBSession, Variant, Result
import asyncio

@app.post("/optimize")
async def start_optimization(original_prompt: str, db: Session = Depends(get_db)):
    # 1. Create session
    session = DBSession(original_prompt=original_prompt)
    db.add(session)
    db.commit()
    db.refresh(session)

    # 2. Count tokens for original
    orig_tokens = count_tokens(original_prompt)
    orig_variant = Variant(session_id=session.id, content=original_prompt, token_count=orig_tokens, is_original=1)
    db.add(orig_variant)
    db.commit()

    # 3. Generate variants
    variant_contents = await variant_generator.generate_variants(original_prompt)
    variants = []
    for content in variant_contents:
        tokens = count_tokens(content)
        v = Variant(session_id=session.id, content=content, token_count=tokens, is_original=0)
        db.add(v)
        variants.append(v)
    db.commit()

    # 4. Run prompts and evaluate (including original)
    all_variants = [orig_variant] + variants
    results_data = []
    
    # Use a semaphore to limit parallel requests to Gemini (Rate Limit Protection)
    sem = asyncio.Semaphore(2) 

    async def process_variant(v):
        async with sem:
            output = await llm_client.run_prompt(v.content, model="gemini-2.5-flash")
            # Small delay between prompt run and evaluation to be safe
            await asyncio.sleep(0.5)
            scores = await evaluator.evaluate(original_prompt, output)
            avg_score = sum(scores.values()) / 3
            
            res = Result(
                variant_id=v.id,
                output=output,
                quality_score=avg_score,
                **scores
            )
            return res

    # Run in parallel to save time
    results_data = await asyncio.gather(*(process_variant(v) for v in all_variants))
    
    for r in results_data:
        db.add(r)
    db.commit()

    # 5. Compile results for response
    # Sort variants by efficiency: Score / TokenCount (normalized)
    # However, since tokens are small, let's just return them ranked by Score with Token count visible
    response_data = []
    for v in all_variants:
        matching_result = next(r for r in results_data if r.variant_id == v.id)
        response_data.append({
            "variant_id": v.id,
            "content": v.content,
            "tokens": v.token_count,
            "is_original": v.is_original == 1,
            "output": matching_result.output,
            "score": matching_result.quality_score,
            "relevance": matching_result.relevance,
            "completeness": matching_result.completeness,
            "clarity": matching_result.clarity
        })

    # Rank by score (descending) then tokens (ascending)
    response_data.sort(key=lambda x: (-x["score"], x["tokens"]))

    return {
        "session_id": session.id,
        "results": response_data,
        "best_variant_id": response_data[0]["variant_id"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
