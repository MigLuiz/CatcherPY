import argparse
import sys
from pathlib import Path

from . import core, storage


def _read(file: str) -> str:
    # Sem popup: o terminal também roda em CI.
    path = Path(file)
    if not path.suffix or not path.is_file():
        raise FileNotFoundError(f"{core.MISSING_FILE_MESSAGE}: {file}")
    return core._read_code(path)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="catcherpy")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("report", "predict", "security"):
        commands.add_parser(name).add_argument("path")
    save = commands.add_parser("save")
    save.add_argument("name")
    save.add_argument("path")
    commands.add_parser("unsave").add_argument("name")
    compare = commands.add_parser("compare")
    compare.add_argument("save1")
    compare.add_argument("save2")
    return parser


def _execute(args: argparse.Namespace) -> int:
    if args.command == "save":
        storage.save(args.name, _read(args.path))
        return 0
    if args.command == "unsave":
        storage.unsave(args.name)
        return 0
    if args.command == "compare":
        result = core.compare(args.save1, args.save2)
        problem = bool(result.regressions)
    elif args.command == "report" and Path(args.path).is_dir():
        results = core.report_folder(args.path)
        for name, revision in results.items():
            print(f"{name}: {revision.model_dump_json(indent=2)}")
        return int(any(r.has_error for r in results.values()))
    else:
        result = getattr(core, args.command)(_read(args.path))
        field = {"report": "has_error", "predict": "has_risk", "security": "has_vulnerability"}
        problem = getattr(result, field[args.command])
    print(result.model_dump_json(indent=2))
    return int(problem)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return _execute(args)
    except Exception as exc:  # qualquer falha deve sair com 2, nunca com 0 ou 1
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
