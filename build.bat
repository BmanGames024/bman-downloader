@echo off
setlocal
cd /d "%~dp0"

echo Checking files...
for %%F in (BmanDownloader.py bman_switch.py bman_settings.py bman_core.py bman_ui.py fatx360.py xgd_to_god.py xgd_extract.py xefu_compat_data.py bman_archive.py bman_hiddenpalace.py Bman_Logo.ico retro\__init__.py retro\bman_core.py retro\bman_ui.py retro\sources.json) do (
    if not exist "%%F" (
        echo.
        echo MISSING: %%F - it must be in the same folder as build.bat
        pause
        exit /b 1
    )
)

echo Installing / updating requirements...
python -m pip install --upgrade pyinstaller customtkinter Pillow curl_cffi py7zr unrar2-cffi
if errorlevel 1 (
    echo.
    echo pip install failed - see the messages above.
    pause
    exit /b 1
)

echo Building BmanDownloader.exe...
python -m PyInstaller --noconfirm --clean --onefile --noconsole --uac-admin --icon="Bman_Logo.ico" ^
    --hidden-import=tkinter --hidden-import=tkinter.filedialog --hidden-import=tkinter.messagebox ^
    --hidden-import=curl_cffi ^
    --hidden-import=bman_archive --collect-submodules=py7zr --collect-all=unrar.cffi ^
    --hidden-import=fatx360 --hidden-import=bman_core --hidden-import=bman_ui --hidden-import=bman_hiddenpalace ^
    --hidden-import=bman_switch --hidden-import=bman_settings --hidden-import=retro --hidden-import=retro.bman_core ^
    --hidden-import=retro.bman_ui --add-data "retro\sources.json;retro" ^
    --hidden-import=xgd_to_god --hidden-import=xgd_extract --hidden-import=xefu_compat_data ^
    BmanDownloader.py

if errorlevel 1 (
    echo.
    echo BUILD FAILED - see the messages above.
    pause
    exit /b 1
)

echo.
echo Done: dist\BmanDownloader.exe
pause
