import requests

print("🧪 Testing Fixed System with Lightweight Groq Reviewer...")

# Test code with intentional typo
test_code = """# Simple Python program to sort numbers
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()
print("Sorted list:", numbersss)
"""

try:
    print("📤 Sending request to fixed API...")
    response = requests.post(
        "http://127.0.0.1:8000/api/review",
        json={
            "code": test_code,
            "language": "python"
        },
        timeout=30
    )
    
    print(f"📥 Response Status: {response.status_code}")
    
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
        
        # Display optimizations
        optimizations = result.get('optimizations', [])
        if optimizations:
            print(f"⚡ Optimizations: {len(optimizations)}")
            for i, opt in enumerate(optimizations, 1):
                print(f"  {i}. {opt.get('type', 'unknown')}")
                print(f"     📝 {opt.get('description', 'No description')}")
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
