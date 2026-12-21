import os
import time
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"
RiskLevel = Literal["low", "medium", "high"]


class Revision(BaseModel):
    has_error: bool
    hint: str


class Prediction(BaseModel):
    has_risk: bool
    risk_level: RiskLevel
    summary: str
    refactor_hint: str


REVISION_CONFIG = types.GenerateContentConfig(
    system_instruction=(
        "Identifique apenas erros reais de sintaxe, exceções óbvias ou loops/lógica quebrada. "
        "Se não houver erro, use has_error=false e hint='Nenhum erro encontrado.'."
    ),
    temperature=0.1,
    max_output_tokens=300,
    response_mime_type="application/json",
    response_schema=Revision,
)

PREDICT_CONFIG = types.GenerateContentConfig(
    system_instruction=(
        "Avalie apenas riscos futuros e necessidade de refatoração (acoplamento, estado mutável, "
        "manutenção). Não reporte erros de sintaxe ou loops. Se não houver risco relevante, "
        "use has_risk=false, risk_level='low', summary='Nenhum risco futuro relevante.' "
        "e refactor_hint='Nenhuma refatoração necessária no momento.'."
    ),
    temperature=0.25,
    max_output_tokens=450,
    response_mime_type="application/json",
    response_schema=Prediction,
)


def _get_client(api_key: str | None = None) -> genai.Client:
    resolved_key = api_key or os.getenv("GEMINI_API_KEY")
    if resolved_key:
        return genai.Client(api_key=resolved_key)
    return genai.Client()


def _generate_with_retry(
    client: genai.Client,
    *,
    model: str,
    contents: str,
    config: types.GenerateContentConfig,
    retries: int = 3,
    base_delay: float = 1.0,
):
    for attempt in range(retries):
        try:
            return client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )
        except errors.ServerError as exc:
            if exc.code != 503 or attempt == retries - 1:
                raise
            time.sleep(base_delay * (2**attempt))


def analyze_code(
    content: str,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
) -> Revision:
    client = _get_client(api_key=api_key)
    response = _generate_with_retry(
        client,
        model=model,
        contents=f"Conteúdo:\n{content}",
        config=REVISION_CONFIG,
    )
    if not response.text:
        return Revision(has_error=False, hint="Resposta vazia do modelo.")
    try:
        return Revision.model_validate_json(response.text)
    except ValidationError:
        return Revision(has_error=False, hint="Falha ao validar resposta estruturada.")


def predict_code(
    content: str,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
) -> Prediction:
    client = _get_client(api_key=api_key)
    response = _generate_with_retry(
        client,
        model=model,
        contents=f"Conteúdo:\n{content}",
        config=PREDICT_CONFIG,
    )
    if not response.text:
        return Prediction(
            has_risk=False,
            risk_level="low",
            summary="Resposta vazia do modelo.",
            refactor_hint="Tente novamente.",
        )
    try:
        return Prediction.model_validate_json(response.text)
    except ValidationError:
        return Prediction(
            has_risk=False,
            risk_level="low",
            summary="Falha ao validar análise preventiva.",
            refactor_hint="Verifique o arquivo analisado.",
        )
