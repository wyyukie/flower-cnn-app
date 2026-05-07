import os
import subprocess
import sys
from pathlib import Path


def main():
    project_dir = Path(__file__).resolve().parent
    app_file = project_dir / "app.py"

    env = os.environ.copy()
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"

    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_file),
        "--server.headless=false",
        "--browser.serverAddress=localhost",
    ]
    subprocess.run(cmd, cwd=str(project_dir), env=env, check=False)


if __name__ == "__main__":
    main()
