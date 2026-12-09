"""Quick test to verify call_gemini implementation"""
import sys
sys.path.insert(0, '.')

try:
    from gemini_client import call_gemini
    print("PASS: Import successful")
    
    # Check the function exists and is not NotImplementedError
    import inspect
    source = inspect.getsource(call_gemini)
    if "NotImplementedError" in source:
        print("FAIL: Function still raises NotImplementedError")
        sys.exit(1)
    else:
        print("PASS: Function implemented")
        
    # Check it has the key parts
    if "start_time" in source and "_make_call" in source and "@retry" in source:
        print("PASS: Has timer, nested function, and retry decorator")
    else:
        print("FAIL: Missing key components")
        sys.exit(1)
        
    print("\nPASS: All basic checks passed. Ready for full tests.")
    
except Exception as e:
    print(f"FAIL: Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
