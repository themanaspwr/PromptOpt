from app.core.llm_client import llm_client
import json

class Evaluator:
    SYSTEM_PROMPT = """
You are a quality control judge for LLM outputs. Your goal is to evaluate the quality of a response based on an original prompt.

Evaluate the Response based on three criteria:
1. Relevance: Does the response directly address the prompt?
2. Completeness: Does the response cover all necessary aspects requested?
3. Clarity: Is the response easy to understand and well-structured?

Score each criterion from 0.0 to 1.0.
Output only a JSON object with these keys: relevance, completeness, clarity.

Example: {"relevance": 0.9, "completeness": 0.8, "clarity": 1.0}
"""

    async def evaluate(self, prompt: str, output: str) -> dict[str, float]:
        eval_prompt = f"Prompt: {prompt}\n\nResponse: {output}\n\nEvaluation (JSON):"
        response = await llm_client.run_prompt(f"{self.SYSTEM_PROMPT}\n\n{eval_prompt}", model="gemini-2.5-flash")
        
        try:
            cleaned_response = response.strip()
            if "```json" in cleaned_response:
                cleaned_response = cleaned_response.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned_response:
                 cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
            
            scores = json.loads(cleaned_response)
            # Ensure all keys exist
            for key in ["relevance", "completeness", "clarity"]:
                if key not in scores:
                    scores[key] = 0.5
            return scores
        except Exception as e:
            print(f"Failed to parse evaluation scores: {e}")
            return {"relevance": 0.5, "completeness": 0.5, "clarity": 0.5}

evaluator = Evaluator()
