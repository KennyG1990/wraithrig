@echo off
setlocal
cd /d "%~dp0"
if not exist ".tmp\camera-fps\site\mediapipe" (
    echo The local WraithRig preview dependencies are missing.
    pause
    exit /b 1
)
set "PYTHONPATH=%CD%\.tmp\camera-fps\site"
set "MPLCONFIGDIR=%CD%\.tmp\camera-fps"
start "" pythonw.exe -B "%CD%\capture_preview.py"
