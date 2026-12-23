# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e este projeto adota o [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.2.0] - 2026-12-23

### Added
- `save()`, `unsave()`, `compare()` e `security()`.
- `report_folder()` e comando de terminal `catcherpy`.
- Suporte a outras linguagens e indicação da linha de cada problema (`Revision.issues`).
- Exceções `AnalysisError` e `SaveError`.

### Changed
- **Atenção:** resposta vazia ou inválida do modelo agora lança `AnalysisError`.
- **Atenção:** `report()` e `predict()` sem conteúdo lançam `ValueError`.
- Títulos dos popups mais claros; `scan()` recusa arquivos binários.

### Fixed
- `scan()` não procura mais arquivos dentro da própria biblioteca.
- `.env` é procurado a partir da pasta atual.
- `publicar.ps1` para quando um comando falha.
- Sobras de formatação em `CHANGELOG.md` e `LICENSE`.

## [1.1.2] - 2026-12-22

### Changed
- Parâmetro `show_popup` substituído por `in_ui` em `report()` e `predict()` (`core.py`).
- Documentação no `README.md` atualizada para refletir `in_ui`, o comportamento de validação do `scan()` e o link para o `CHANGELOG.md`.

### Added
- Validação em `scan()` para caminhos sem extensão ou inexistentes, exibindo o popup `"Arquivo não encontrado"` com a mensagem `"O alvo não foi encontrado, verifique novamente o nome/o caminho do arquivo"` antes de lançar `FileNotFoundError`.
- Arquivo `CHANGELOG.md` criado para registrar o histórico de releases.

## [0.1.1] - 2026-12-21

### Added
- Base inicial do pacote `catcherpy` com `scan()`, `report()`, `predict()`, `analyze_code()`, `predict_code()` e modelos `Revision` e `Prediction`.
