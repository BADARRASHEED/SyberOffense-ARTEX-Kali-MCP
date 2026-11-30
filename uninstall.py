#!/usr/bin/env python3

import sys
import shutil
import subprocess
from pathlib import Path
from install import stop_existing_service

BASE_DIR = Path(__file__).resolve().parent
SERVICE = "syberoffense-mcp.service"
SERVICE_FILE = Path.home() / ".config/systemd/user" / SERVICE


def main():
    print("=" * 60)
    print("SyberOffense ARTEX Kali MCP Uninstaller")
    print("Version: 1.0.0")
    print("=" * 60)

    print("\nThe following components will be removed:")
    print("- MCP systemd service")
    print("- Authentication token")
    print("- Generated configuration")
    print("- Python virtual environment")

    answer = input("\nProceed with uninstallation? [y/N]: ")

    if answer.strip().lower() != "y":
        print("Uninstallation cancelled.")
        return

    stop_existing_service()

    if SERVICE_FILE.exists():
        subprocess.run(
            ["systemctl", "--user", "disable", SERVICE],
            check=True
        )

        SERVICE_FILE.unlink()

        subprocess.run(
            ["systemctl", "--user", "daemon-reload"],
            check=True
        )

        print("[PASS] MCP service removed")

    for name in ("mcp.token", "config.json"):
        path = BASE_DIR / name

        if path.exists() or path.is_symlink():
            path.unlink()
            print(f"[PASS] {name} removed")

    venv = BASE_DIR / ".venv"

    if venv.is_symlink():
        sys.exit("[FAIL] Unexpected virtual environment symlink")

    if venv.is_dir():
        shutil.rmtree(venv)
        print("[PASS] Virtual environment removed")

    print("\nUNINSTALLATION SUCCESSFUL")
    print("ARTEX and source files preserved.")


if __name__ == "__main__":
    main()
