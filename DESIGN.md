# DESIGN.md - PromptOpt

## Overview
PromptOpt is an LLM prompt optimization platform that uses a multi-step loop to reduce token usage while maintaining or improving output quality.

## Core Logic: The Optimization Loop
1. **Input**: User provides a prompt.
2. **Analysis**: Initial token count using `tiktoken`.
3. **Variation**: An LLM generates 3-5 variations focused on brevity and clarity.
4. **Execution**: All variants (including original) are run against the target model.
5. **Evaluation**: An "Evaluator" LLM scores each result (0-1) based on relevance, completeness, and clarity.
6. **Ranking**: Results are ranked by `Score / TokenCount` (or similar efficiency metric).
7. **Recommendation**: The variant with the best balance is recommended.

## Components

### Backend (FastAPI)
- `tiktoken`: For local token estimation.
- `SQLAlchemy`: To persist optimization sessions and history.
- `httpx`: For asynchronous LLM API calls.

### Frontend (React + Vite)
- UI for multi-variant comparison.
- Real-time optimization progress status.
- Dark mode theme for better focus.

## Data Schema (SQLite)
- `Session`: Root of an optimization request.
- `Variant`: Individual prompt version.
- `Result`: LLM output, token count, and evaluation scores.
