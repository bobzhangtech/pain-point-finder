from typing import Literal

import httpx
from pydantic import BaseModel, Field, ValidationError

from hn import search, clean

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:2b"
IDEA = "a tool that tracks personal finances automatically, without spreadsheets"


class Verdict(BaseModel):
    is_pain_point: bool
    match: Literal["direct", "adjacent", "none"]
    intensity: int = Field(ge=1, le=5)
    willing_to_pay_signal: bool
    quote: str


def judge(idea, text):
    prompt = f"""Business idea: {idea}

Comment: {text}

Judge this comment.
- is_pain_point: is the author describing a problem they personally have?
- match: how closely does that problem relate to the idea?
- intensity: 1 (mild) to 5 (severe)
- willing_to_pay_signal: do they mention paying, or building a workaround?
- quote: copy one short sentence from the comment, word for word."""

    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "format": Verdict.model_json_schema(),
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_ctx": 4096},
    }
    response = httpx.post(OLLAMA_URL, json=body, timeout=300)
    response.raise_for_status()
    content = response.json()["message"]["content"]
    return Verdict.model_validate_json(content)


if __name__ == "__main__":
    for hit in search("frustrated with spreadsheets", limit=5):
        text = clean(hit.get("comment_text", ""))[:4000]
        print(text[:200])
        try:
            verdict = judge(IDEA, text)
            print(verdict)
            print("Quote is real:", verdict.quote in text)
        except ValidationError as error:
            print("Bad reply from model:", error)
        print("---")
