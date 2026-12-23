from types import SimpleNamespace

import pytest

import catcherpy
from catcherpy import ai, cli

OK = '{"has_error": false, "hint": "ok", "issues": []}'


def fake(monkeypatch, text):
    models = SimpleNamespace(generate_content=lambda **_: SimpleNamespace(text=text))
    monkeypatch.setattr(ai, "_get_client", lambda api_key=None: SimpleNamespace(models=models))


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def test_save_rules():
    catcherpy.save("a", "x = 1")
    for name, content in (("a", "x = 2"), ("b", "x = 1")):
        with pytest.raises(catcherpy.SaveError):
            catcherpy.save(name, content)
    with pytest.raises(TypeError):
        catcherpy.save(1, "y")
    catcherpy.unsave("a")
    with pytest.raises(catcherpy.SaveError):
        catcherpy.unsave("a")


def test_invalid_answer_and_empty_content(monkeypatch):
    fake(monkeypatch, "{")
    with pytest.raises(catcherpy.AnalysisError):
        catcherpy.report("x = 1")
    with pytest.raises(ValueError):
        catcherpy.report("  ")


def test_folder_and_cli(monkeypatch, tmp_path):
    fake(monkeypatch, OK)
    (tmp_path / "a.js").write_text("let x = 1;")
    (tmp_path / ".env").write_text("KEY=1")
    (tmp_path / "data.json").write_text("{}")
    assert list(catcherpy.report_folder(tmp_path)) == ["a.js"]
    assert cli.main(["report", "a.js"]) == 0
    assert cli.main(["report", "missing.py"]) == 2


def test_compare_and_security(monkeypatch):
    catcherpy.save("a", "x = 1")
    catcherpy.save("b", "x = 2")
    fake(monkeypatch, '{"has_changes":true,"summary":"s","improvements":[],"regressions":[],"verdict":"v"}')
    assert catcherpy.compare("a", "b").has_changes
    fake(monkeypatch, '{"has_vulnerability":false,"severity":"low","summary":"s","vulnerabilities":[]}')
    assert not catcherpy.security("x = 1").has_vulnerability
