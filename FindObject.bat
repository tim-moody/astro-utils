@echo off
python "%~dp0FindObject.py" %*
exit /b %errorlevel%
