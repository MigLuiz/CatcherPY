import inspect
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from .ai import DEFAULT_MODEL, Prediction, Revision, analyze_code, predict_code

_last_content: str = ""
_last_revision: Revision | None = None
_last_prediction: Prediction | None = None


def _resolve_path(file: str | Path) -> Path:
    path = Path(file)

    if path.is_absolute() or path.exists():
        return path

    stack = inspect.stack()
    if len(stack) > 2:
        caller_dir = Path(stack[2].filename).resolve().parent
        candidate_caller = caller_dir / path
        if candidate_caller.exists():
            return candidate_caller

    module_dir = Path(__file__).resolve().parent
    return module_dir / path


def _show_popup(title: str, message: str) -> None:
    root = tk.Tk()
    root.withdraw()
    try:
        messagebox.showinfo(title, message)
    finally:
        root.destroy()


def scan(file: str | Path) -> str:
    global _last_content
    path = _resolve_path(file)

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
    show_popup: bool = True,
) -> Revision:
    global _last_revision
    target = _last_content if content is None else content

    revision = analyze_code(target, api_key=api_key, model=model)
    _last_revision = revision

    if show_popup:
        _show_popup(f"Erro: {revision.has_error}", revision.hint)

    return revision


def predict(
    content: str | None = None,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    show_popup: bool = True,
) -> Prediction:
    global _last_prediction
    target = _last_content if content is None else content

    prediction = predict_code(target, api_key=api_key, model=model)
    _last_prediction = prediction

    if show_popup:
        title = f"Risco: {prediction.risk_level.upper()}"
        body = f"{prediction.summary}\n\nRefatoração: {prediction.refactor_hint}"
        _show_popup(title, body)

    return prediction