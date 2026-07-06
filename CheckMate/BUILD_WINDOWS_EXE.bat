@echo off
echo Installing dependencies...
python -m pip install flask waitress pyinstaller --quiet

echo Building CheckMate.exe...
python -m PyInstaller CheckMate.spec --distpath dist_windows --workpath build_windows --noconfirm

echo.
echo Done! Your CheckMate.exe is in the dist_windows folder.
echo Double-click CheckMate.exe to run -- no Python needed.
pause
