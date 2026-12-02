@echo off
cd /d "%~dp0"
py -m pip install Pillow
if errorlevel 1 goto fail
py make_images.py
if errorlevel 1 goto fail
echo Done. Upload index.html and img folder.
pause
exit /b 0
:fail
echo Failed. Check Python installation or internet connection.
pause
