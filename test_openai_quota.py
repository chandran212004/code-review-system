import requests

print("🧪 Testing OpenAI Quota Status...")

# Simple test with minimal code to check quota
simple_code = "print('hello')"

try:
    print("📤 Testing with minimal code to check OpenAI quota...")
    response = requests.post(
        "http://127.0.0.1:8000/api/review",
        json={
            "code": simple_code,
            "language": "python"
        },
        timeout=30
    )
    
    print(f"📥 Response Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Success: {result.get('success')}")
        
        # Check if we get quota error
        issues = result.get('issues', [])
        if any('quota' in str(issue).lower() or '429' in str(issue) for issue in issues):
            print("❌ QUOTA ISSUE: OpenAI API quota exceeded")
            print("💡 SOLUTION: Add credits to your OpenAI account at https://platform.openai.com/account/billing")
        else:
            print("✅ OpenAI API working - no quota issues!")
            
        print(f"Issues: {len(issues)}")
        for issue in issues:
            print(f"  - {issue.get('message', 'No message')}")
            
    else:
        print(f"❌ Server Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Request failed: {e}")

print("\n💡 If you see quota errors, you need to:")
print("1. Go to https://platform.openai.com/account/billing")
print("2. Add a payment method")
print("3. Add credits to your account")
print("4. Then the CrewAI system will work perfectly!")
