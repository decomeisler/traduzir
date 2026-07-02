@echo off
rem Inicia o Tradutor de PDF. Na primeira vez, instala o que for preciso.
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo  O Python nao foi encontrado neste computador.
  echo  1. Baixe em: https://www.python.org/downloads/
  echo  2. Ao instalar, MARQUE a opcao "Add python.exe to PATH".
  echo  3. Depois, abra este arquivo de novo.
  echo.
  pause
  exit /b 1
)

if not exist .venv (
  echo Preparando o aplicativo pela primeira vez... isso leva 1-2 minutos.
  python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt

echo.
echo  Abrindo o Tradutor de PDF no navegador...
echo  Para encerrar, feche esta janela.
echo.
start "" http://localhost:5000
python app.py
pause
