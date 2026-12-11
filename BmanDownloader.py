"""Bman Downloader - start the app from this file (and build the exe from it).

bman_core.py, bman_ui.py and bman_switch.py must sit next to it, and the Retro
Downloader's files in the retro\\ folder beside them. Start with --retro to open
straight into the Retro Downloader.

The window can switch between the two apps from the button at the bottom of the
sidebar; bman_switch.py does the switching.

On Windows the app runs as Administrator, because reading and writing an Xbox 360
hard drive (FATX) means opening the raw disk, which Windows only allows for
elevated programs. The built exe asks for this through its manifest
(--uac-admin / --windows-uac-admin). Run from source, this file asks instead:
it starts itself again elevated, and Windows shows the usual UAC prompt. Say No
and the app still opens, just without HDD access. Start with --no-admin to skip
the prompt."""
from __future__ import annotations

import os
import sys

import bman_switch

ELEVATED_FLAG = "--elevated"     # added to the relaunch, so a refused prompt can't loop
NO_ADMIN_FLAG = "--no-admin"


def main() -> int:
    start = "retro" if "--retro" in sys.argv[1:] else "main"
    return bman_switch.run(start)


def _is_admin() -> bool:
    import ctypes
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _relaunch_as_admin() -> bool:
    """Start this script again elevated. True if Windows started it (the user said Yes)."""
    import ctypes
    import subprocess
    script = os.path.abspath(sys.argv[0])
    args = [a for a in sys.argv[1:] if a != ELEVATED_FLAG] + [ELEVATED_FLAG]
    params = subprocess.list2cmdline([script] + args)
    try:
        # ShellExecuteW returns a value above 32 on success; 5 means the UAC prompt was refused.
        result = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, params, os.path.dirname(script), 1)
        return int(result) > 32
    except Exception:
        return False


if __name__ == "__main__":
    from_source = not getattr(sys, "frozen", False) and "__compiled__" not in globals()
    if sys.platform == "win32" and from_source:
        if (not _is_admin() and ELEVATED_FLAG not in sys.argv[1:]
                and NO_ADMIN_FLAG not in sys.argv[1:]):
            if _relaunch_as_admin():
                sys.exit(0)          # the elevated copy takes over
            # Prompt refused or failed: carry on without admin (HDD mode will say so).
        import ctypes
        try:
            kernel32 = ctypes.WinDLL('kernel32')
            user32 = ctypes.WinDLL('user32')
            hWnd = kernel32.GetConsoleWindow()
            if hWnd:
                user32.ShowWindow(hWnd, 0)
        except Exception:
            pass
    sys.exit(main())
