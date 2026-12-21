import os
import sys
from pathlib import Path

STARTUP_DIR = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
LAUNCHER_PATH = STARTUP_DIR / "DeskSense.vbs"


def sync_startup(enabled: bool) -> None:
    """Add or remove DeskSense from Windows Startup based on user preference."""
    if not enabled:
        if LAUNCHER_PATH.exists():
            LAUNCHER_PATH.unlink()
        return

    project_root = Path(__file__).parent.parent
    main_script = project_root / "main.py"
    python_exe = Path(sys.executable)

    # pythonw.exe runs silently without opening a terminal window
    pythonw = python_exe.with_name("pythonw.exe")
    runner = pythonw if pythonw.exists() else python_exe

    vbs_content = (
        'Set WshShell = CreateObject("WScript.Shell")\n'
        f'WshShell.CurrentDirectory = "{project_root}"\n'
        f'WshShell.Run """{runner}"" ""{main_script}""", 0, False\n'
    )
    LAUNCHER_PATH.write_text(vbs_content, encoding="utf-8")