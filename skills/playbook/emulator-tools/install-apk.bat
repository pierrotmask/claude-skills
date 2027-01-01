@echo off
chcp 932 >nul
set ADB=%USERPROFILE%\Android\Sdk\platform-tools\adb.exe
if "%~1"=="" (echo Drag an APK file onto this icon. & pause & exit /b 1)
"%ADB%" -e get-state >nul 2>&1 || (echo Start the test phone first, and keep only one running. & pause & exit /b 1)
"%ADB%" -e install -r "%~1" || (echo Install failed. & pause & exit /b 1)
"%ADB%" -e root >nul
"%ADB%" -e wait-for-device
"%ADB%" -e push "%~dp0fix-arm-libs.sh" /data/local/tmp/fix-arm-libs.sh >nul
"%ADB%" -e shell sh /data/local/tmp/fix-arm-libs.sh
echo Done. Open the app on the test phone.
pause
