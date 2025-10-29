import requests
import json

print("🧪 Testing Frontend API Call...")

# Test real buggy Python code with syntax errors
test_code = """numbers = Iinput("Enter numbers separated by space: )
numbers = list(map(int, numbers.split()))
numbers.sort()
print("Sorted numbers:", Nnumbers)/"""

try:
    print("📤 Making API call exactly like frontend...")
    response = requests.post(
        "http://127.0.0.1:8000/api/review",
        json={
            "code": test_code,
            "language": "python"
        },
        headers={
            "Content-Type": "application/json"
        },
        timeout=30
    )
    
    print(f"📥 Response Status: {response.status_code}")
    print(f"📥 Response Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        result = response.json()
        
        print("\n🔍 FULL API RESPONSE:")
        print("=" * 50)
        print(json.dumps(result, indent=2))
        print("=" * 50)
        
        print(f"\n✅ Success: {result.get('success')}")
        print(f"🔍 Issues Found: {len(result.get('issues', []))}")
        print(f"⚡ Optimizations: {len(result.get('optimizations', []))}")
        print(f"📊 Metadata Available: {'metadata' in result}")
        
        # Check each field that frontend expects
        issues = result.get('issues', [])
        if issues:
            print("\n📋 ISSUES DETAILS:")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. Type: {issue.get('type')}")
                print(f"     Severity: {issue.get('severity')}")
                print(f"     Message: {issue.get('message')}")
                print(f"     Suggestion: {issue.get('suggestion')}")
                print()
        else:
            print("\n❌ NO ISSUES IN RESPONSE - This is why frontend shows 'No Issues found'")
            
        # Check metadata for complete fixed code
        metadata = result.get('metadata', {})
        if metadata:
            print(f"\n📊 METADATA:")
            print(f"  Total Issues: {metadata.get('total_issues')}")
            print(f"  Original Code Available: {'original_code' in metadata}")
            print(f"  Complete Fixed Code Available: {'complete_fixed_code' in metadata}")
            
            if 'complete_fixed_code' in metadata:
                print(f"\n🔧 COMPLETE FIXED CODE:")
                print("=" * 30)
                print(metadata['complete_fixed_code'])
                print("=" * 30)
        
        # Check if the response structure matches what frontend expects
        expected_fields = ['success', 'language', 'issues', 'optimizations', 'summary']
        missing_fields = [field for field in expected_fields if field not in result]
        if missing_fields:
            print(f"\n⚠️ Missing fields: {missing_fields}")
        else:
            print(f"\n✅ All expected fields present")
            
    else:
        print(f"❌ API Error: {response.status_code}")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"❌ Request failed: {e}")
    import traceback
    traceback.print_exc()
