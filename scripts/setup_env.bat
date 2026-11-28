@echo off
REM Setup. Run from an Anaconda Prompt in the project folder: scripts\setup_env.bat
REM Creates a Python 3.11 env "qhorizon" and registers it as a Jupyter kernel.
cd /d "%~dp0\.."
call conda create -y -n qhorizon python=3.11 || goto :err
call conda run --no-capture-output -n qhorizon python -m pip install -r requirements.txt || goto :err
call conda run --no-capture-output -n qhorizon python -c "import qhorizon; print('import qhorizon OK')" || goto :err
call conda run --no-capture-output -n qhorizon python -m pytest -q || goto :err
call conda run --no-capture-output -n qhorizon python -m ipykernel install --user --name qhorizon --display-name "Python 3.11 (qhorizon)" || goto :err
echo.
echo DONE. Open notebooks\main.ipynb with the kernel "Python 3.11 (qhorizon)".
pause
exit /b 0
:err
echo FAILED at the step above. See README.md, "If conda fails".
pause
exit /b 1
