import inspect
import os
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from .ai import (
    DEFAULT_MODEL,
    AnalysisError,
    Comparison,
    Prediction,
    Revision,
    SecurityReport,
    analyze_code,
    compare_code,
    predict_code,
    security_code,
)
from .storage import get_save

_last_content: str = ""
_last_revision: Revision | None = None
_last_prediction: Prediction | None = None

MISSING_FILE_TITLE = "Arquivo não encontrado"
MISSING_FILE_MESSAGE = (
    "O alvo não foi encontrado, verifique novamente o nome/o caminho do arquivo"
)


SKIP_DIRS = {"venv", "env", "node_modules", "build", "dist", "__pycache__", "target"}
# Lista fechada: evita enviar à API arquivos de dados ou segredos por engano.
CODE_SUFFIXES = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".c", ".h", ".cpp", ".hpp",
    ".cs", ".go", ".rs", ".rb", ".php", ".swift", ".scala", ".sh", ".ps1", ".sql",
    ".html", ".css", ".vue", ".lua", ".r", ".dart",
}
MAX_FILES = 50
MAX_FILE_BYTES = 200_000


def _resolve_path(file: str | Path) -> Path:
    path = Path(file)
    if path.is_absolute() or path.exists():
        return path
    stack = inspect.stack()
    if len(stack) > 2:
        candidate = Path(stack[2].filename).resolve().parent / path
        if candidate.exists():
            return candidate
    return path


def _show_popup(title: str, message: str) -> None:
    try:
        root = tk.Tk()
    except tk.TclError:  # ambiente sem interface gráfica
        print(f"{title}: {message}", file=sys.stderr)
        return
    root.withdraw()
    try:
        messagebox.showinfo(title, message)
    finally:
        root.destroy()


def _read_code(path: Path) -> str:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    if b"\0" in data:
        raise ValueError(f"Arquivo binário não pode ser analisado: {path}")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def scan(file: str | Path) -> str:
    global _last_content
    raw_path = Path(file)
    path = _resolve_path(raw_path)

    if not raw_path.suffix or not path.is_file():
        _show_popup(MISSING_FILE_TITLE, MISSING_FILE_MESSAGE)
        raise FileNotFoundError(f"{MISSING_FILE_MESSAGE}: {file}")

    _last_content = ""  # evita reutilizar o arquivo anterior se a leitura falhar
    _last_content = _read_code(path)
    return _last_content


def _target(content: str | None, in_ui: bool) -> str:
    target = _last_content if content is None else content
    if not target.strip():
        message = "Nenhum conteúdo para analisar. Use scan() ou informe o código."
        if in_ui:
            _show_popup("Sem conteúdo", message)
        raise ValueError(message)
    return target


def _issue_lines(revision: Revision) -> str:
    return "".join(f"\nLinha {i.line}: {i.description}" for i in revision.issues)


def report(
    content: str | None = None,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> Revision:
    global _last_revision
    revision = analyze_code(_target(content, in_ui), api_key=api_key, model=model)
    _last_revision = revision
    if in_ui:
        title = "Erro encontrado" if revision.has_error else "Nenhum erro"
        _show_popup(title, revision.hint + _issue_lines(revision))
    return revision


def _folder_files(folder: Path) -> list[Path]:
    files = []
    for current, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS]
        for name in names:
            path = Path(current) / name
            if (
                not name.startswith(".")
                and path.suffix.lower() in CODE_SUFFIXES
                and not path.is_symlink()
                and path.stat().st_size <= MAX_FILE_BYTES
            ):
                files.append(path)
    return sorted(files)


def report_folder(
    folder: str | Path,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> dict[str, Revision]:
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError(f"Pasta não encontrada: {folder}")
    files = _folder_files(folder)
    if len(files) > MAX_FILES:
        raise ValueError(f"A pasta tem {len(files)} arquivos; o limite é {MAX_FILES}.")

    results: dict[str, Revision] = {}
    for path in files:
        name = path.relative_to(folder).as_posix()
        try:
            content = _read_code(path)
            if content.strip():
                results[name] = analyze_code(content, api_key=api_key, model=model)
        except (AnalysisError, ValueError) as exc:
            raise AnalysisError(f"Falha em {name}: {exc}") from exc
    if not results:
        raise ValueError(f"Nenhum arquivo de código encontrado em: {folder}")

    if in_ui:
        failed = {n: r for n, r in results.items() if r.has_error}
        text = "\n\n".join(f"{n}: {r.hint}{_issue_lines(r)}" for n, r in failed.items())
        title = "Erro encontrado" if failed else "Nenhum erro"
        _show_popup(title, text or f"{len(results)} arquivo(s) analisado(s).")
    return results


def predict(
    content: str | None = None,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> Prediction:
    global _last_prediction
    prediction = predict_code(_target(content, in_ui), api_key=api_key, model=model)
    _last_prediction = prediction
    if in_ui:
        _show_popup(
            f"Risco: {prediction.risk_level.upper()}",
            f"{prediction.summary}\n\nRefatoração: {prediction.refactor_hint}",
        )
    return prediction


def compare(
    save1: str,
    save2: str,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> Comparison:
    comparison = compare_code(get_save(save1), get_save(save2), api_key=api_key, model=model)
    if in_ui:
        better = "".join(f"\n+ {item}" for item in comparison.improvements)
        worse = "".join(f"\n- {item}" for item in comparison.regressions)
        _show_popup(
            f"Comparação: {save1} → {save2}",
            f"{comparison.summary}\n{better}{worse}\n\n{comparison.verdict}",
        )
    return comparison


def security(
    content: str | None = None,
    *,
    api_key: str | None = None,
    model: str = DEFAULT_MODEL,
    in_ui: bool = False,
) -> SecurityReport:
    result = security_code(_target(content, in_ui), api_key=api_key, model=model)
    if in_ui:
        title = "Falha de segurança" if result.has_vulnerability else "Nenhuma falha encontrada"
        details = "".join(
            f"\n\nLinha {v.line} ({v.severity}): {v.description}\nCorreção: {v.fix}"
            for v in result.vulnerabilities
        )
        _show_popup(title, result.summary + details)
    return result
