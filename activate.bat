@echo off
REM Ativar Virtual Environment
echo Ativando ambiente virtual...
call .\venv\Scripts\activate.bat
echo.
echo ✅ Ambiente virtual ativado!
echo.
echo Comandos úteis:
echo   - python --version     (verificar versão)
echo   - pip list             (listar pacotes)
echo   - make docker-compose-up (subir stack)
echo   - pytest               (rodar testes)
echo.
echo Para desativar: deactivate
