# publicar.ps1 - Limpa builds antigos, gera novos e envia ao PyPI

$ErrorActionPreference = "Stop"

Write-Host "1. Limpando pastas de build antigas..." -ForegroundColor Cyan
Remove-Item -Recurse -Force dist, build, src\*.egg-info -ErrorAction SilentlyContinue

Write-Host "2. Atualizando ferramentas (build e twine)..." -ForegroundColor Cyan
py -m pip install --upgrade build twine

Write-Host "3. Gerando novos pacotes (.whl e .tar.gz)..." -ForegroundColor Cyan
py -m build

Write-Host "4. Enviando para o PyPI..." -ForegroundColor Cyan
$token = Read-Host "Cole seu token do PyPI (pypi-...)" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($token)
$env:TWINE_USERNAME = "__token__"
$env:TWINE_PASSWORD = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

try {
    py -m twine upload dist/*
    if ($LASTEXITCODE -ne 0) { throw "Falha no upload para o PyPI." }
    Write-Host "Publicação concluída com sucesso!" -ForegroundColor Green
}
finally {
    Remove-Item Env:TWINE_PASSWORD -ErrorAction SilentlyContinue
    Remove-Item Env:TWINE_USERNAME -ErrorAction SilentlyContinue
    [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($BSTR)
}
