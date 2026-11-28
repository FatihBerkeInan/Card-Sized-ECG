@echo off
setlocal
set "ARDUINO_CLI=%~dp0..\..\arduino-cli\arduino-cli.exe"
if not exist "%ARDUINO_CLI%" set "ARDUINO_CLI=arduino-cli.exe"
"%ARDUINO_CLI%" compile --fqbn arduino:avr:pro:cpu=8MHzatmega328 --build-property build.f_cpu=1500000L --output-dir "%~dp0hex" "%~dp0ThumbECG"
pause
