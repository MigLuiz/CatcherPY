# CatcherPY

Biblioteca Python para **escanear e analisar código-fonte** usando a API do Gemini (`google-genai`).

---

## Sumário

- [Pré-requisitos](#pré-requisitos)
- [Instalação e configuração](#instalação-e-configuração)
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
