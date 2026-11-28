@echo off
REM Step 0 laptop setup. Run from an Anaconda Prompt: scripts\setup_env.bat
REM Creates a Python 3.11 env "qhorizon" (reviewer requirement) and registers it as a Jupyter kernel.
cd /d "%~dp0\.."
call conda create -y -n qhorizon python=3.11 || goto :err
call conda run --no-capture-output -n qhorizon python -m pip install -r requirements.txt || goto :err
call conda run --no-capture-output -n qhorizon python -c "import qhorizon; print('import qhorizon OK')" || goto :err
call conda run --no-capture-output -n qhorizon python -m pytest -q || goto :err
call conda run --no-capture-output -n qhorizon python -m ipykernel install --user --name qhorizon --display-name "Python 3.11 (qhorizon)" || goto :err
call conda run --no-capture-output -n qhorizon python scripts\compat_check.py > results\compat_check_laptop.txt 2>&1
type results\compat_check_laptop.txt
echo.
echo DONE. Paste the JSON above into the chat.
pause
exit /b 0
:err
echo FAILED at the step above. Paste the error into the chat.
pause
exit /b 1
