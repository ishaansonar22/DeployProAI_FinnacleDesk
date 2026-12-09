"""Run check.py and save results"""
import sys
import subprocess
import json

result = subprocess.run(
    [sys.executable, "check.py"],
    capture_output=True,
    text=True
)

output = {
    "returncode": result.returncode,
    "stdout": result.stdout,
    "stderr": result.stderr
}

with open("check_results.json", "w") as f:
    json.dump(output, f, indent=2)

print(result.stdout)
sys.exit(result.returncode)
