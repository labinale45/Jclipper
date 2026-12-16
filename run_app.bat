@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Creating the JClipper Python environment...
  py -3 -m venv .venv
  if errorlevel 1 (
    echo Could not create .venv. Install Python 3.10 or newer and try again.
    pause
    exit /b 1
  )
)

if not exist ".venv\.jclipper-deps-installed" (
  echo Installing JClipper dependencies. This may take a few minutes the first time...
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  if errorlevel 1 (
    echo Could not update pip. Check your internet connection and try again.
    pause
    exit /b 1
  )
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Dependency installation failed. Check the error above, then run this file again.
    pause
    exit /b 1
  )
  >".venv\.jclipper-deps-installed" echo installed
)

if not exist "models" mkdir "models"
if not exist "models\face_detection_yunet_2023mar.onnx" (
  echo Downloading the facecam detector used by automatic framing...
  powershell -NoProfile -Command "try { Invoke-WebRequest -Uri 'https://github.com/opencv/opencv_zoo/raw/refs/heads/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx' -OutFile 'models\face_detection_yunet_2023mar.onnx.tmp'; Move-Item -Force 'models\face_detection_yunet_2023mar.onnx.tmp' 'models\face_detection_yunet_2023mar.onnx' } catch { Write-Host 'Could not download the detector. Use Set facecam area manually in the framing menu.' }"
)

if not defined PORT (
  set "PORT=8765"
  powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { exit 1 }" >nul 2>&1
  if errorlevel 1 (
    set "PORT=8766"
    echo Port 8765 is already in use; using port 8766 instead.
  )
)
if not defined OLLAMA_HOST if exist "ollama_host.txt" set /p OLLAMA_HOST=<"ollama_host.txt"
if not defined OLLAMA_MODEL if exist "ollama_model.txt" set /p OLLAMA_MODEL=<"ollama_model.txt"
set "PATH=%~dp0.venv\Scripts;%~dp0.tools\whisper.cpp\Release;%PATH%"

echo LLM model: %OLLAMA_MODEL%
echo LLM host: %OLLAMA_HOST%
where ffmpeg >nul 2>&1
if errorlevel 1 echo Warning: ffmpeg is not on PATH. Rendering will fail until ffmpeg is installed.
where yt-dlp >nul 2>&1
if errorlevel 1 echo Warning: yt-dlp is unavailable in the app environment.
where whisper-cli >nul 2>&1
if errorlevel 1 echo Warning: whisper-cli is unavailable. Install whisper.cpp or add it under .tools\whisper.cpp\Release.
echo Starting JClipper at http://127.0.0.1:%PORT%
".venv\Scripts\python.exe" -u app\server.py
set "APP_EXIT=%ERRORLEVEL%"
echo.
if not "%APP_EXIT%"=="0" echo JClipper exited with code %APP_EXIT%. Keep this window open and note the error above.
pause
exit /b %APP_EXIT%
