import requests

print("🧪 Testing Improved CrewAI System with Better Syntax Detection...")

# Test code with intentional typo
test_code = """# Simple Python program to sort numbers
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()
print("Sorted list:", numbersss)
"""

# Test code with valid syntax (should not flag as error)
valid_code = """# Valid Python code
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()  # This is correct usage
print("Sorted list:", numbers)
"""

def test_code_review(code, description):
    print(f"\n📋 Testing: {description}")
    print("=" * 50)
    
    try:
        response = requests.post(
            "http://127.0.0.1:8000/api/review",
            json={
                "code": code,
                "language": "python"
            },
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        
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
            
            print(f"📊 Overall Quality: {result.get('summary', {}).get('overall_quality', 'N/A')}")
            
            return result
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return None

# Test 1: Code with typo (should detect)
result1 = test_code_review(test_code, "Code with Variable Typo")

# Test 2: Valid code (should not flag false positives)
result2 = test_code_review(valid_code, "Valid Python Code")

# Analysis
print("\n🎯 ANALYSIS RESULTS:")
print("=" * 50)

if result1:
    typo_detected = any("numbersss" in str(issue).lower() or 
                       ("variable" in str(issue).lower() and "typo" in str(issue).lower())
                       for issue in result1.get('issues', []))
    if typo_detected:
        print("✅ GOOD: Typo detection working correctly")
    else:
        print("❌ ISSUE: Typo not detected")

if result2:
    false_positives = len([issue for issue in result2.get('issues', []) 
                          if issue.get('type') in ['syntax_error', 'method_usage']])
    if false_positives == 0:
        print("✅ GOOD: No false positives for valid code")
    else:
        print(f"⚠️ ISSUE: {false_positives} false positive(s) detected")

print("\n🚀 System Status: Improved syntax detection implemented!")
