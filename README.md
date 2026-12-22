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
- [Licença](#licença)

---

## Pré-requisitos

| Requisito | Detalhes |
| --- | --- |
| **Python** | Instalado junto com o `pip` |
| **Chave da API do Gemini** | Gerada no Google AI Studio e salva como `GEMINI_API_KEY` |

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
| `catcherpy.scan(target)` | Lê o código-fonte que será analisado |
| `catcherpy.report(target, ...)` | Revisa o código já escrito |
| `catcherpy.predict(target, ...)` | Antecipa falhas e riscos futuros |

### 1. `catcherpy.scan(target)`

Lê o código-fonte de um arquivo e o prepara para as funções de análise.

- **Entrada:** caminho do arquivo, como `str` ou `Path` (ex.: `"main.py"` ou `__file__`).
- **Saída:** o conteúdo do código (geralmente `str`) ou um objeto aceito por `report()` e `predict()`.
- **Falhas comuns:** arquivo inexistente, codificação diferente de UTF-8 (comum no Windows) ou uso de `__file__` no modo interativo, onde ele não existe (`NameError`).

```python
import catcherpy

# Lê um arquivo específico
codigo = catcherpy.scan("main.py")

# Lê o próprio arquivo em execução
codigo_proprio = catcherpy.scan(__file__)
```

### 2. `catcherpy.report(target, ...)`

Gera um relatório de revisão do código com a API do Gemini. É indicada para revisar o que acabou de ser escrito: erros evidentes, legibilidade e boas práticas.

**Como funciona internamente** (`core.py` → `ai.py`, função `analyze_code` com `REVISION_CONFIG`):

1. Recebe o resultado de `scan()` (ou um alvo equivalente).
2. Define o modelo e a chave da API (argumento `api_key`, variável `GEMINI_API_KEY` ou arquivo `.env`).
3. Chama `client.models.generate_content(...)`, com novas tentativas em caso de falha (`tenacity`).
4. Entrega o relatório e, com `show_popup=True`, também o exibe em uma janela.

```python
import catcherpy

codigo = catcherpy.scan("main.py")

# Modo interativo: abre uma janela com o resultado
catcherpy.report(codigo, show_popup=True)

# Modo silencioso: útil para CI e logs
revisao = catcherpy.report(codigo, show_popup=False)
print(revisao)
```

### 3. `catcherpy.predict(target, ...)`

Faz uma análise preditiva: aponta pontos frágeis, gargalos, casos de borda, regressões e falhas prováveis antes de o código ir para produção.

- **Diferença para o `report()`:** o `report()` avalia o que está escrito; o `predict()` antecipa o que pode dar errado na execução.
- **Configuração:** usa a mesma `GEMINI_API_KEY` e também aceita `show_popup`.

```python
import catcherpy

codigo = catcherpy.scan("main.py")

previsao = catcherpy.predict(codigo, show_popup=False)
print(previsao)
```

---

## Fluxo completo para testes

```python
import catcherpy


def auditar_arquivo(caminho: str) -> None:
    alvo = catcherpy.scan(caminho)

    relatorio = catcherpy.report(alvo, show_popup=False)
    risco = catcherpy.predict(alvo, show_popup=False)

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

## Licença

Consulte o arquivo [LICENSE](LICENSE) para mais detalhes.
