"""Run tests and save results to JSON"""
import sys
import subprocess
import json

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module1.py", "-v", "--tb=short"],
    capture_output=True,
    text=True
)

output = {
    "returncode": result.returncode,
    "stdout": result.stdout,
    "stderr": result.stderr
}

with open("test_results.json", "w") as f:
    json.dump(output, f, indent=2)

print(result.stdout)
print(result.stderr, file=sys.stderr)
sys.exit(result.returncode)
