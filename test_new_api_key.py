#!/usr/bin/env python3
"""
Test script to verify the new OpenAI API key works with the code review system
"""
import requests
import json

def test_api():
    """Test the code review API with new OpenAI key"""
    
    # Test code with intentional typo
    test_code = """numbers = input('Enter numbers separated by space: ')
numbers = list(map(int, numbers.split()))
numbers.sort()
print('Sorted numbers:', numbersss)"""
    
    # API endpoint
    url = "http://127.0.0.1:8000/api/review"
    
    # Request payload
    payload = {
        "code": test_code,
        "language": "python"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    print("🚀 Testing code review API with new OpenAI key...")
    print(f"Code to review:\n{test_code}")
    print("\n" + "="*50)
    
    try:
        # Make request
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API call successful!")
            print(f"Found {len(result.get('issues', []))} issues")
            print(f"Found {len(result.get('optimizations', []))} optimizations")
            
            # Print issues found
            for i, issue in enumerate(result.get('issues', []), 1):
                print(f"Issue {i}: {issue.get('message', 'No message')}")
                
            print("\n🎉 NEW OPENAI API KEY IS WORKING!")
            return True
        else:
            print(f"❌ API call failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_api()
    if success:
        print("\n✅ OpenAI quota issue resolved! The system is working with the new API key.")
    else:
        print("\n❌ There are still issues with the system. Please check the logs.")
