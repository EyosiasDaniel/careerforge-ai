"""Bounded OpenAI structured-output adapter."""
import json

from openai import OpenAI, APIError, APITimeoutError, RateLimitError
from pydantic import ValidationError

from app.core.config import get_llm_settings
from app.core.prompts import CAREER_ADVISOR_PROMPT
from app.schemas.career_advice import CareerAdvice


class AdvisorError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code


def generate_advice(context: dict) -> CareerAdvice:
    return generate_structured(context, CAREER_ADVISOR_PROMPT, CareerAdvice, 1500)


def generate_structured(context: dict, prompt: str, schema, max_tokens: int):
    settings = get_llm_settings()
    if not settings.api_key or not settings.model:
        raise AdvisorError(503, "Career advisor is not configured.")
    try:
        with OpenAI(api_key=settings.api_key, timeout=30.0, max_retries=1,
                    base_url="https://api.openai.com/v1") as client:
            response = client.responses.parse(
                model=settings.model,
                instructions=prompt,
                input=json.dumps(context, allow_nan=False),
                text_format=schema,
                max_output_tokens=max_tokens,
                store=False,
            )
        if response.status != "completed" or response.output_parsed is None:
            raise AdvisorError(502, "No complete structured advice returned.")
        return schema.model_validate(response.output_parsed)
    except APITimeoutError:
        raise AdvisorError(504, "Career advisor timed out.") from None
    except RateLimitError:
        raise AdvisorError(503, "Career advisor temporarily unavailable.") from None
    except (APIError, ValidationError, ValueError):
        raise AdvisorError(502, "Career advisor could not generate advice.") from None
