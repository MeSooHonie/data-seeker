@echo off
setlocal
pushd "%~dp0"
echo Data Seeker by Jordan Holmes
echo Choose a folder of approved documents. This computer keeps a searchable copy.
echo Close this window to stop the studio. No model is downloaded.
where py >nul 2>&1
if errorlevel 1 (
  python seeker.py studio
) else (
  py -3 seeker.py studio
)
if errorlevel 1 pause
popd
