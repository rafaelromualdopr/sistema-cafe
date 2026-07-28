@echo off
REM Sobe o sistema. Cria o ambiente virtual e instala as dependencias na primeira vez.
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo Criando ambiente virtual...
    python -m venv venv || goto :erro
)

echo Verificando dependencias...
venv\Scripts\python.exe -m pip install -q -r requirements.txt || goto :erro

echo Iniciando o sistema...
venv\Scripts\python.exe -m streamlit run app.py
goto :fim

:erro
echo.
echo Falhou. Confira se o Python esta instalado e no PATH.
pause

:fim
