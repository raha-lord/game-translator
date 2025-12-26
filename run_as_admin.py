"""
Helper script to run Game Translator with administrator privileges.
This is necessary for global hotkeys to work.
"""
import ctypes
import sys
import os


def is_admin():
    """Check if running with admin privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def run_as_admin():
    """Re-run the script with administrator privileges."""
    if is_admin():
        # Already admin, run the main application
        print("Running with administrator privileges...")
        import main
        return

    # Not admin - request elevation
    print("Requesting administrator privileges...")

    # Get the Python executable and script path
    script = os.path.abspath("main.py")

    try:
        # Request UAC elevation
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",  # Run as administrator
            sys.executable,  # Python executable
            f'"{script}"',  # Script to run
            None,
            1  # SW_SHOWNORMAL
        )
    except Exception as e:
        print(f"Failed to request admin privileges: {e}")
        print("\nPlease run the application manually as administrator:")
        print("1. Right-click on GameTranslator.exe")
        print("2. Select 'Run as administrator'")
        input("\nPress Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    run_as_admin()
