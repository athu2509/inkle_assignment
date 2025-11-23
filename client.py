#!/usr/bin/env python3
"""
Simple CLI client for the Tourism Agent API.
Usage: python client.py
"""
import urllib.request
import urllib.parse
import json
import sys

def main():
    print("✈️  Travel Assistant")
    print("-" * 50)
    
    # Get user input
    place = input("How can I help you? ")
    
    if not place.strip():
        print("Please enter a destination!")
        return
    
    # Make API request
    try:
        print("\nSearching... ✈️\n")
        
        # Build URL with query parameters
        params = urllib.parse.urlencode({"place": place})
        url = f"http://localhost:8000/plan?{params}"
        
        # Make request
        with urllib.request.urlopen(url, timeout=60) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                # Print the formatted summary
                print(data.get("summary", "No summary available"))
            elif response.status == 404:
                data = json.loads(response.read().decode())
                error = data.get("detail", {}).get("error", "Place not found")
                print(f"❌ {error}")
            else:
                print(f"❌ Error: {response.status}")
                
    except urllib.error.HTTPError as e:
        if e.code == 404:
            try:
                # Parse the error response from the server
                error_content = e.read().decode()
                data = json.loads(error_content)
                detail = data.get("detail", {})
                
                # Handle nested error message structure
                if isinstance(detail, dict):
                    print(f"❌ {detail.get('error', 'Place not found')}")
                else:
                    print(f"❌ {detail}")
            except Exception:
                print("❌ Place not found")
        else:
            print(f"❌ Server Error: {e.code}")
            
    except urllib.error.URLError as e:
        print("❌ Cannot connect to the server!")
        print("Make sure the server is running: uvicorn main:app --reload")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
