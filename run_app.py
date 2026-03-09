import subprocess
import time

print("Starting Backend...")

backend = subprocess.Popen(
    ["python", "-m", "uvicorn", "main:app", "--reload"],
    cwd="backend"
)

time.sleep(3)

print("Starting Frontend...")

frontend = subprocess.Popen(
    ["python", "-m", "streamlit", "run", "app.py"],
    cwd="frontend"
)

backend.wait()
frontend.wait()