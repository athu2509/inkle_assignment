#!/usr/bin/env python3
"""
Demo script showing error handling in the Tourism Agent
"""
import urllib.request
import urllib.parse
import json

def test_case(description, query):
    print(f"\n{'='*60}")
    print(f"TEST: {description}")
    print(f"{'='*60}")
    print(f"Query: {query}")
    print(f"-"*60)
    
    try:
        params = urllib.parse.urlencode({"place": query})
        url = f"http://localhost:8000/plan?{params}"
        
        with urllib.request.urlopen(url, timeout=60) as response:
            data = json.loads(response.read().decode())
            print(f"✅ Status: {response.status}")
            print(f"\nResponse:")
            print(json.dumps(data, indent=2))
            
    except urllib.error.HTTPError as e:
        print(f"❌ Status: {e.code}")
        error_data = json.loads(e.read().decode())
        print(f"\nError Response:")
        print(json.dumps(error_data, indent=2))
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔥 Tourism Agent Error Handling Demo")
    
    # Test 1: Successful request
    test_case(
        "✅ Successful Request", 
        "Paris"
    )
    
    # Test 2: Non-existent place
    test_case(
        "❌ Non-existent Place Error", 
        "Atlantis12345"
    )
    
    # Test 3: Empty/Invalid input
    test_case(
        "❌ Invalid Input", 
        "   "
    )
    
    # Test 4: Very obscure place
    test_case(
        "⚠️ Obscure Place (might not have attractions)", 
        "Timbuktu"
    )
    
    print(f"\n{'='*60}")
    print("Demo complete! ✨")
    print(f"{'='*60}\n")
