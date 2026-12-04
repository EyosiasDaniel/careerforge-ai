"""Load local configuration without requiring credentials at startup."""
import os
from pathlib import Path
from dataclasses import dataclass, field
from dotenv import load_dotenv


@dataclass(frozen=True)
class LLMSettings:
    api_key: str = field(repr=False)
    model: str = "gpt-4o-mini"


def get_llm_settings() -> LLMSettings:
    load_dotenv(Path(__file__).resolve().parents[3] / ".env", override=False)
    return LLMSettings(
        api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
    )
