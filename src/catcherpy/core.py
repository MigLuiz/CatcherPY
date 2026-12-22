import inspect
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from .ai import DEFAULT_MODEL, Prediction, Revision, analyze_code, predict_code

_last_content: str = ""
_last_revision: Revision | None = None
_last_prediction: Prediction | None = None

MISSING_FILE_TITLE = "Arquivo não encontrado"
MISSING_FILE_MESSAGE = (
    "O alvo não foi encontrado, verifique novamente o nome/o caminho do arquivo"
)


def _resolve_path(file: str | Path) -> Path:
    path = Path(file)
    if path.is_absolute() or path.exists():
        return path
    stack = inspect.stack()
    if len(stack) > 2:
        candidate = Path(stack[2].filename).resolve().parent / path
        if candidate.exists():
            return candidate
    return Path(__file__).resolve().parent / path


def _show_popup(title: str, message: str) -> None:
    root = tk.Tk()
    root.withdraw()
    try:
        messagebox.showinfo(title, message)
    finally:
        root.destroy()


def scan(file: str | Path) -> str:
    global _last_content
    raw_path = Path(file)
    path = _resolve_path(raw_path)

    if not raw_path.suffix or not path.exists():
        _show_popup(MISSING_FILE_TITLE, MISSING_FILE_MESSAGE)
        raise FileNotFoundError(f"{MISSING_FILE_MESSAGE}: {file}")

    try:
        _last_content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        _last_content = path.read_text(encoding="cp1252", errors="replace")
    return _last_content


def report(
    content: str | None = None,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> Revision:
    global _last_revision
    target = _last_content if content is None else content
    revision = analyze_code(target, api_key=api_key, model=model)
    _last_revision = revision
    if in_ui:
        _show_popup(f"Erro: {revision.has_error}", revision.hint)
    return revision


def predict(
    content: str | None = None,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> Prediction:
    global _last_prediction
    target = _last_content if content is None else content
    prediction = predict_code(target, api_key=api_key, model=model)
    _last_prediction = prediction
    if in_ui:
        _show_popup(
            f"Risco: {prediction.risk_level.upper()}",
            f"{prediction.summary}\n\nRefatoração: {prediction.refactor_hint}",
        )
    return prediction
