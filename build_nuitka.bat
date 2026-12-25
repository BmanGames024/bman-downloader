@echo off
setlocal
cd /d "%~dp0"

echo Checking files...
for %%F in (BmanDownloader.py bman_switch.py bman_settings.py bman_core.py bman_ui.py fatx360.py xgd_to_god.py xgd_extract.py xefu_compat_data.py bman_archive.py bman_hiddenpalace.py Bman_Logo.ico retro\__init__.py retro\bman_core.py retro\bman_ui.py retro\sources.json) do (
    if not exist "%%F" (
        echo.
        echo MISSING: %%F - it must be in the same folder as build_nuitka.bat
        pause
        exit /b 1
    )
)

echo Installing / updating build requirements...
python -m pip install --upgrade nuitka ordered-set zstandard customtkinter Pillow curl_cffi py7zr unrar2-cffi
if errorlevel 1 (
    echo.
    echo pip install failed - see the messages above.
    pause
    exit /b 1
)

echo.
echo Finding Tcl/Tk folders...
if not exist "find_tcltk.py" (
    echo MISSING: find_tcltk.py - it must be in the same folder as build_nuitka.bat
    pause
    exit /b 1
)
set "TCL_DIR="
set "TK_DIR="
for /f "usebackq tokens=1,* delims==" %%A in (`python find_tcltk.py`) do (
    if "%%A"=="TCL" set "TCL_DIR=%%B"
    if "%%A"=="TK" set "TK_DIR=%%B"
)

if not defined TCL_DIR goto :no_tk
if not defined TK_DIR goto :no_tk
echo   Tcl: %TCL_DIR%
echo   Tk : %TK_DIR%

echo.
echo Building BmanDownloader.exe with Nuitka (first build can take 10+ minutes)...
python -m nuitka ^
    --onefile ^
    --assume-yes-for-downloads ^
    --windows-console-mode=disable ^
    --windows-uac-admin ^
    --windows-icon-from-ico=Bman_Logo.ico ^
    --enable-plugin=tk-inter ^
    --tcl-library-dir="%TCL_DIR%" ^
    --tk-library-dir="%TK_DIR%" ^
    --include-package=customtkinter ^
    --include-package=curl_cffi --include-package-data=curl_cffi ^
    --include-module=bman_archive --include-package=py7zr --include-package=unrar.cffi ^
    --include-module=bman_switch --include-module=bman_settings --include-module=bman_core --include-module=bman_ui --include-module=bman_hiddenpalace ^
    --include-package=retro --include-data-files=retro/sources.json=retro/sources.json ^
    --include-module=fatx360 --include-module=xgd_to_god --include-module=xgd_extract --include-module=xefu_compat_data ^
    --output-dir=dist ^
    --output-filename=BmanDownloader.exe ^
    --remove-output ^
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
exit /b 0

:no_tk
echo.
echo Could not find Tcl/Tk. Your Python seems to be missing tkinter.
echo Test it with:   python -c "import tkinter; tkinter._test()"
echo If that fails, re-run the Python installer, choose Modify, and tick "tcl/tk and IDLE".
pause
exit /b 1
