from app.core.llm_client import llm_client
import json

class VariantGenerator:
    SYSTEM_PROMPT = """
You are an expert prompt engineer. Your goal is to rewrite the provided prompt to be more concise and token-efficient while preserving its exact meaning, intent, and constraints.

Generate 3-5 variations. 
For each variation, follow these themes:
1. Ultra-concise: Minimum tokens possible.
2. Structured: Use bullet points or clear headers to improve clarity and reduce fluff.
3. Natural: Concise but fluent and easy for the model to follow.

Output the results as a JSON array of strings.
Example: ["variation 1", "variation 2", "variation 3"]
"""

    async def generate_variants(self, original_prompt: str) -> list[str]:
        prompt = f"Original Prompt: {original_prompt}\n\nRewritten Variants (JSON array):"
        response = await llm_client.run_prompt(f"{self.SYSTEM_PROMPT}\n\n{prompt}", model="gemini-2.5-flash")
        
        try:
            # Basic parsing, might need cleaning if LLM adds markdown
            cleaned_response = response.strip()
            if "```json" in cleaned_response:
                cleaned_response = cleaned_response.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned_response:
                 cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
            
            variants = json.loads(cleaned_response)
            return variants if isinstance(variants, list) else [response]
        except Exception as e:
            print(f"Failed to parse variants: {e}")
            return [response]

variant_generator = VariantGenerator()
