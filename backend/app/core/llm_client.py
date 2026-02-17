import asyncio
import httpx
import os
from typing import Optional

class LLMClient:
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "your-gemini-api-key")
        self.base_url = base_url

    async def run_prompt(self, prompt: str, model: str = "gemini-2.5-flash", retries: int = 3) -> str:
        async with httpx.AsyncClient() as client:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7
            }
            
            for attempt in range(retries + 1):
                try:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=30.0
                    )
                    
                    if response.status_code == 429:
                        if attempt < retries:
                            wait_time = (2 ** attempt) + 1
                            print(f"Rate limited (429). Waiting {wait_time}s before retry {attempt + 1}/{retries}...")
                            await asyncio.sleep(wait_time)
                            continue
                        else:
                            return f"Error: Rate limit exceeded (429) after {retries} retries."
                            
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                except Exception as e:
                    if attempt < retries:
                        await asyncio.sleep(1)
                        continue
                    return f"Error: {str(e)}"

# Global instance
llm_client = LLMClient()
