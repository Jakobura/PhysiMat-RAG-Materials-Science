import json
import re
from groq import Groq


class LLMClient:
    """Groq-backed LLM client used by all PhysiMat-RAG agents."""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.client = Groq(api_key=api_key) if api_key else None

    def require_client(self):
        if self.client is None:
            raise RuntimeError(
                "GROQ_API_KEY is missing. Copy .env.example to .env and add a valid Groq API key."
            )

    def text(self, system_prompt: str, user_prompt: str, temperature: float = 0.1) -> str:
        self.require_client()
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        return (content or "").strip()

    @staticmethod
    def _extract_json(text: str):
        """Parse plain JSON or a JSON object wrapped in markdown/prose."""
        text = (text or "").strip()
        try:
            return json.loads(text)
        except Exception:
            pass

        fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S | re.I)
        if fenced:
            try:
                return json.loads(fenced.group(1))
            except Exception:
                pass

        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            candidate = text[start:end + 1]
            try:
                return json.loads(candidate)
            except Exception:
                pass

        return {"raw": text}

    def json(self, system_prompt: str, user_prompt: str):
        # We request strict JSON in the prompt and parse defensively so the
        # project remains portable across Groq-hosted models.
        json_system = (
            system_prompt
            + "\nReturn ONLY one valid JSON object. Do not use markdown code fences."
        )
        content = self.text(json_system, user_prompt, temperature=0.1)
        return self._extract_json(content)
