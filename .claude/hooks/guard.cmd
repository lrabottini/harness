@echo off
rem Wrapper do guard para Windows. Usa o launcher oficial "py -3".
rem Se o Python não existir ou o guard bloquear, sai com código 2 (bloqueia a ação).
py -3 "%~dp0guard.py"
if errorlevel 1 (
  echo [HARNESS · BLOQUEADO] Python 3 nao encontrado ou guard falhou; acao bloqueada por seguranca. Instale Python 3 pelo python.org com o launcher py. 1>&2
  exit /b 2
)
exit /b 0
