import requests

print("Testing simple API request...")

try:
    response = requests.post(
        "http://127.0.0.1:8000/api/review",
        json={
            "code": "print('hello')",
            "language": "python"
        },
        timeout=10
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Success: {result.get('success', False)}")
        print(f"Issues: {len(result.get('issues', []))}")
        print(f"Summary: {result.get('summary', {}).get('overall_quality', 'N/A')}")
    else:
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Request failed: {e}")
