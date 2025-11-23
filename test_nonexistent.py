#!/usr/bin/env python3
"""
Simple test to demonstrate error handling for non-existent places
"""
import urllib.request
import urllib.parse
import json

def test_nonexistent_place():
    """Test what happens when we query a non-existent place"""
    
    test_cases = [
        ("Atlantis12345", "Completely made-up place"),
        ("XYZ999", "Random string"),
        ("Neverland", "Fictional place"),
        ("   ", "Empty/whitespace input"),
    ]
    
    print("=" * 70)
    print("🔍 NON-EXISTENT PLACE ERROR HANDLING DEMO")
    print("=" * 70)
    print()
    
    for place, description in test_cases:
        print(f"📍 Test: {description}")
        print(f"   Query: '{place}'")
        print("-" * 70)
        
        try:
            params = urllib.parse.urlencode({"place": place})
            url = f"http://localhost:8000/plan?{params}"
            
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode())
                print(f"   ✅ Status: {response.status}")
                print(f"   Response: {json.dumps(data, indent=6)}")
                
        except urllib.error.HTTPError as e:
            print(f"   ❌ HTTP Status: {e.code}")
            error_data = json.loads(e.read().decode())
            print(f"   Error Response:")
            print(json.dumps(error_data, indent=6))
            
        except Exception as e:
            print(f"   ❌ Exception: {type(e).__name__}: {e}")
        
        print()
    
    print("=" * 70)
    print("✨ Demo Complete!")
    print("=" * 70)

if __name__ == "__main__":
    test_nonexistent_place()
