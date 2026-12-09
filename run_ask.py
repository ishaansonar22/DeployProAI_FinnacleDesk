"""Run ask.py and save output to JSON"""
import sys
import subprocess
import json

result = subprocess.run(
    [sys.executable, "ask.py", "What is FinnacleDesk?", "--as", "E012"],
    capture_output=True,
    text=True
)

# Parse the JSON output from ask.py
try:
    response_data = json.loads(result.stdout)
    
    # Save complete output
    output = {
        "returncode": result.returncode,
        "response": response_data,
        "stderr": result.stderr
    }
    
    with open("ask_results.json", "w") as f:
        json.dump(output, f, indent=2)
    
    # Print summary
    print(f"Return code: {result.returncode}")
    print(f"Reply: {response_data.get('reply', 'N/A')[:100]}")
    if 'usage' in response_data:
        usage = response_data['usage']
        print(f"Usage - Input: {usage.get('input_tokens')}, Output: {usage.get('output_tokens')}, Total: {usage.get('total_tokens')}")
    
except json.JSONDecodeError as e:
    print(f"Failed to parse JSON: {e}")
    print(f"stdout: {result.stdout[:500]}")
    print(f"stderr: {result.stderr[:500]}")
    sys.exit(1)

sys.exit(result.returncode)
