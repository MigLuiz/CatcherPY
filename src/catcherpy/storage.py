import hashlib
import json
from pathlib import Path


class SaveError(ValueError):
    """Operação inválida com saves."""


def _file() -> Path:
    return Path.cwd() / ".catcherpy" / "saves.json"


def _load() -> dict[str, str]:
    path = _file()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise SaveError(f"Arquivo de saves corrompido: {path}") from exc
    if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
        raise SaveError(f"Arquivo de saves corrompido: {path}")
    return data


def _write(data: dict[str, str]) -> None:
    path = _file()
    path.parent.mkdir(exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def _check_name(name: str) -> None:
    if not isinstance(name, str):
        raise TypeError("O nome do save deve ser uma string.")
    if not name.strip():
        raise SaveError("O nome do save não pode ser vazio.")


def _digest(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8", "surrogatepass")).hexdigest()


def save(name: str, target: str) -> None:
    """Salva uma versão do código com o nome informado."""
    _check_name(name)
    if not isinstance(target, str) or not target.strip():
        raise SaveError("O target deve ser o código (texto não vazio) retornado por scan().")
    data = _load()
    if name in data:
        raise SaveError(f"Já existe um save chamado '{name}'.")
    digest = _digest(target)
    for other, content in data.items():
        if _digest(content) == digest:
            raise SaveError(f"Este conteúdo já está salvo como '{other}'.")
    data[name] = target
    _write(data)


def unsave(name: str) -> None:
    """Apaga o save com o nome informado."""
    _check_name(name)
    data = _load()
    if name not in data:
        raise SaveError(f"Save '{name}' não encontrado.")
    del data[name]
    _write(data)


def get_save(name: str) -> str:
    _check_name(name)
    data = _load()
    if name not in data:
        raise SaveError(f"Save '{name}' não encontrado.")
    return data[name]
