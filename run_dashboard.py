import subprocess, sys, os

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "modules/dashboard/app.py",
        "--server.port", "8501",
        "--server.headless", "false",
    ])