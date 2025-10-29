import requests

print("🧪 Testing Simple Server on port 8001...")

test_code = """# Simple Python program to sort numbers
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()
print("Sorted list:", numbersss)
"""

try:
    # Test health endpoint
    print("📋 Testing health endpoint...")
    health_response = requests.get("http://127.0.0.1:8001/api/health")
    print(f"Health Status: {health_response.status_code}")
    if health_response.status_code == 200:
        print(f"Health Data: {health_response.json()}")
    
    # Test review endpoint
    print("\n🔍 Testing review endpoint...")
    response = requests.post(
        "http://127.0.0.1:8001/api/review",
        json={
            "code": test_code,
            "language": "python"
        },
        timeout=30
    )
    
    print(f"Review Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Success: {result.get('success', False)}")
        print(f"🔍 Issues Found: {len(result.get('issues', []))}")
        
        # Display issues
        for i, issue in enumerate(result.get('issues', []), 1):
            print(f"  {i}. [{issue.get('severity', 'unknown').upper()}] {issue.get('type', 'unknown')}")
            print(f"     📝 {issue.get('message', 'No message')}")
            if issue.get('suggestion'):
                print(f"     💡 {issue.get('suggestion')}")
            print()
        
        # Check for variable name detection
        found_typo = any("numbersss" in str(issue).lower() or 
                        ("variable" in str(issue).lower() and "typo" in str(issue).lower())
                        for issue in result.get('issues', []))
        
        if found_typo:
            print("🎉 SUCCESS! AI detected the variable name typo!")
        else:
            print("⚠️ Variable name typo not detected")
            
        print(f"📊 Overall Quality: {result.get('summary', {}).get('overall_quality', 'N/A')}")
        
    else:
        print(f"❌ API Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Request failed: {e}")
    import traceback
    traceback.print_exc()
