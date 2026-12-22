# CatcherPY

Biblioteca Python para **escanear e analisar código-fonte** usando a API do Gemini (`google-genai`).

---

## Sumário

- [Pré-requisitos](#pré-requisitos)
- [Instalação e configuração](#instalação-e-configuração)
- [Funções](#funções)
- [Fluxo completo para testes](#fluxo-completo-para-testes)
- [Trocar a chave da API](#trocar-a-chave-da-api)
- [Atualizar a biblioteca](#atualizar-a-biblioteca)
- [Desinstalar e remover a configuração](#desinstalar-e-remover-a-configuração)
- [Changelog](#changelog)
- [Licença](#licença)

---

## Pré-requisitos

| Requisito | Detalhes |
| --- | --- |
| **Python** | 3.10 ou superior, instalado junto com o `pip` |
| **Chave da API do Gemini** | Gerada no Google AI Studio e salva como `GEMINI_API_KEY` |
| **Tkinter** | Usado para exibir os popups (normalmente já incluído no Python para Windows) |

---

## Instalação e configuração

> Os comandos deste guia são para o **Windows PowerShell**.

### 1. Instale a biblioteca

```powershell
py -m pip install catcherpy
```

### 2. Configure a chave da API

Troque `SUA_CHAVE_AQUI` pela sua chave real:

```powershell
# Salva a chave para o seu usuário (vale para os próximos terminais)
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "SUA_CHAVE_AQUI", "User")

# Ativa a chave no terminal que já está aberto
$env:GEMINI_API_KEY = "SUA_CHAVE_AQUI"
```

---

## Funções

| Função | Para que serve |
| --- | --- |
| `catcherpy.scan(file)` | Lê o código-fonte que será analisado |
| `catcherpy.report(content, ...)` | Revisa o código já escrito |
| `catcherpy.predict(content, ...)` | Antecipa falhas e riscos futuros |

### 1. `catcherpy.scan(file)`

Lê o código-fonte de um arquivo e o prepara para as funções de análise.

- **Entrada:** caminho do arquivo, como `str` ou `Path` (ex.: `"main.py"` ou `__file__`).
- **Saída:** o conteúdo do arquivo, como `str`.
- **Codificação:** lê em UTF-8 e, se falhar, tenta `cp1252` (comum no Windows).

**Validação do caminho:** se o caminho não tiver extensão ou o arquivo não existir, o `scan()`:

1. Exibe o popup **"Arquivo não encontrado"**, com a mensagem *"O alvo não foi encontrado, verifique novamente o nome/o caminho do arquivo"*.
2. Lança `FileNotFoundError`.

> **Atenção:** arquivos sem extensão (ex.: `Dockerfile`) são recusados, mesmo que existam. O popup do `scan()` aparece sempre que a validação falha, independentemente do parâmetro `in_ui`.

```python
import catcherpy

# Lê um arquivo específico
codigo = catcherpy.scan("main.py")

# Lê o próprio arquivo em execução
codigo_proprio = catcherpy.scan(__file__)

# Trata um caminho inválido
try:
    catcherpy.scan("arquivo_inexistente.py")
except FileNotFoundError as erro:
    print(erro)
```

> No modo interativo do Python, `__file__` não existe e gera `NameError`.

### 2. `catcherpy.report(content, ...)`

Gera um relatório de revisão do código com a API do Gemini. É indicada para revisar o que acabou de ser escrito: erros de sintaxe, exceções óbvias e lógica ou loops quebrados.

| Parâmetro | Padrão | Descrição |
| --- | --- | --- |
| `content` | `None` | Código a analisar. Se omitido, usa o último lido por `scan()` |
| `api_key` | `None` | Chave da API. Se omitida, usa `GEMINI_API_KEY` |
| `model` | `DEFAULT_MODEL` | Modelo do Gemini utilizado |
| `in_ui` | `False` | Se `True`, também exibe o resultado em uma janela |

**Retorno:** objeto `Revision`, com os campos `has_error` e `hint`.

**Como funciona internamente** (`core.py` → `ai.py`, função `analyze_code` com `REVISION_CONFIG`):

1. Recebe o resultado de `scan()` (ou um texto com código).
2. Define o modelo e a chave da API (argumento `api_key`, variável `GEMINI_API_KEY` ou arquivo `.env`).
3. Chama `client.models.generate_content(...)`, com até 3 tentativas em caso de erro 503 do servidor.
4. Retorna o relatório e, com `in_ui=True`, também o exibe em uma janela.

```python
import catcherpy

codigo = catcherpy.scan("main.py")

# Modo interativo: abre uma janela com o resultado
catcherpy.report(codigo, in_ui=True)

# Modo padrão (sem janela): útil para CI e logs
revisao = catcherpy.report(codigo)
print(revisao)
```

### 3. `catcherpy.predict(content, ...)`

Faz uma análise preditiva: avalia riscos futuros e necessidade de refatoração, como acoplamento, estado mutável e problemas de manutenção.

- **Diferença para o `report()`:** o `report()` procura erros no que está escrito; o `predict()` aponta o que pode se tornar um problema depois.
- **Parâmetros:** os mesmos do `report()`, incluindo `in_ui` (padrão `False`).
- **Retorno:** objeto `Prediction`, com os campos `has_risk`, `risk_level` (`low`, `medium` ou `high`), `summary` e `refactor_hint`.

```python
import catcherpy

codigo = catcherpy.scan("main.py")

previsao = catcherpy.predict(codigo)
print(previsao)

# Com janela de resultado
catcherpy.predict(codigo, in_ui=True)
```

> **Migrando de versões anteriores:** o parâmetro `show_popup` foi substituído por `in_ui` em `report()` e `predict()`. Atualize suas chamadas, pois `show_popup` não é mais aceito.

---

## Fluxo completo para testes

```python
import catcherpy


def auditar_arquivo(caminho: str) -> None:
    alvo = catcherpy.scan(caminho)

    relatorio = catcherpy.report(alvo, in_ui=False)
    risco = catcherpy.predict(alvo, in_ui=False)

    print("=== REPORT ===")
    print(relatorio)
    print("\n=== PREDICT ===")
    print(risco)


if __name__ == "__main__":
    auditar_arquivo(__file__)
```

---

## Trocar a chave da API

Troque `NOVA_CHAVE_AQUI` pela nova chave:

```powershell
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "NOVA_CHAVE_AQUI", "User")
$env:GEMINI_API_KEY = "NOVA_CHAVE_AQUI"
```

---

## Atualizar a biblioteca

Baixe a versão mais recente disponível no PyPI:

```powershell
py -m pip install --upgrade --no-cache-dir catcherpy
```

---

## Desinstalar e remover a configuração

### 1. Remova o pacote

```powershell
py -m pip uninstall -y catcherpy
```

### 2. Apague a chave da API

```powershell
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", $null, "User")
Remove-Item Env:GEMINI_API_KEY -ErrorAction SilentlyContinue
```

> **Atenção ao arquivo `.env`:** se o projeto tiver um arquivo `.env` com a linha `GEMINI_API_KEY=`, apague ou atualize essa linha também.

> **Atenção às dependências:** pacotes compartilhados, como `google-genai`, `pydantic` e `python-dotenv`, não são removidos automaticamente pelo `pip uninstall`.

---

## Changelog

Consulte o arquivo [CHANGELOG.md](CHANGELOG.md) para ver o histórico de versões.

---
## Licença

Consulte o arquivo [LICENSE](LICENSE) para mais detalhes.
