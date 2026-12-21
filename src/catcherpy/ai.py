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
    hint: str  # Ex.: "Nenhum erro encontrado." ou "Verifique o nome da variável em 'nom'."


class Prediction(BaseModel):
    has_risk: bool
    risk_level: RiskLevel
    summary: str          # Ex.: "Risco moderado por estado global mutável."
    refactor_hint: str    # Dica curta de arquitetura/refatoração sem reescrever o código.


REVISION_CONFIG = types.GenerateContentConfig(
    system_instruction=(
        "Você é um analisador estático estrito de código Python. "
        "Identifique APENAS erros reais que já causam falha de sintaxe, exceção em tempo de execução "
        "(como NameError, TypeError, ZeroDivisionError) ou bug de lógica/loop evidente. "
        "NÃO reporte estilo, formatação, tipagem fraca nem sugestões de refatoração. "
        "Só marque has_error=true se puder apontar um identificador, linha ou expressão exata do código. "
        "Se o código rodar sem erro real, use has_error=false e hint='Nenhum erro encontrado.'."
    ),
    temperature=0.1,
    max_output_tokens=300,
    response_mime_type="application/json",
    response_schema=Revision,
)

PREDICT_CONFIG = types.GenerateContentConfig(
    system_instruction=(
        "Você é um revisor de arquitetura e manutenção preventiva de código Python. "
        "Avalie EXCLUSIVAMENTE riscos futuros e necessidade de refatoração: acoplamento, "
        "estado global mutável, falta de validação de entrada, fragilidade de contratos/tipos "
        "ao crescer o projeto, dificuldade de teste ou manutenção. "
        "É PROIBIDO mencionar erros de sintaxe, erros de execução imediatos, NameError, "
        "loops ou qualquer item que pertença à análise de bugs atuais. "
        "Se não houver risco futuro relevante, use has_risk=false, risk_level='low', "
        "summary='Nenhum risco futuro relevante.' e "
        "refactor_hint='Nenhuma refatoração necessária no momento.' "
        "Se houver risco, dê uma dica curta sem reescrever o código completo."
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


def _format_code_prompt(content: str) -> str:
    numbered_lines = "\n".join(
        f"{idx}: {line}" for idx, line in enumerate(content.splitlines(), start=1)
    )
    return f"Arquivo Python (com numeração de linhas):\n```python\n{numbered_lines}\n```"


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
        contents=_format_code_prompt(content),
        config=REVISION_CONFIG,
    )

    if not response.text:
        return Revision(has_error=False, hint="Resposta vazia do modelo.")

    try:
        return Revision.model_validate_json(response.text)
    except ValidationError:
        return Revision(
            has_error=False,
            hint="Não foi possível interpretar a resposta estruturada do modelo.",
        )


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
        contents=_format_code_prompt(content),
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
            summary="Não foi possível interpretar a análise preventiva.",
            refactor_hint="Verifique o tamanho ou formato do arquivo analisado.",
        )