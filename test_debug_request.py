import requests

test_code = """# Simple Python program to sort numbers
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()
print("Sorted list:", numbersss)
"""

print("Testing with debug logging...")

try:
    response = requests.post(
        "http://127.0.0.1:8000/api/review",
        json={
            "code": test_code,
            "language": "python"
        },
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Success: {result.get('success', False)}")
        print(f"Issues: {len(result.get('issues', []))}")
        for issue in result.get('issues', []):
            print(f"  - {issue.get('type')}: {issue.get('message')}")
    else:
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Request failed: {e}")
