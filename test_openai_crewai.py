import requests

print("🧪 Testing OpenAI CrewAI Integration...")

# Test the status endpoint first
try:
    print("📋 Checking server status...")
    response = requests.get("http://127.0.0.1:8000/api/test", timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Server Status: {data.get('message')}")
        print(f"🔑 OpenAI Configured: {data.get('openai_configured')}")
        print(f"🔑 Groq Configured: {data.get('groq_configured')}")
        print(f"🤖 CrewAI Enabled: {data.get('crewai_enabled')}")
        print(f"🔧 System Type: {data.get('system_type')}")
        
        if data.get('crewai_enabled'):
            print("\n🎉 SUCCESS: CrewAI with OpenAI is ENABLED!")
        else:
            print("\n⚠️ CrewAI is not fully initialized (may use fallback)")
            
    else:
        print(f"❌ Server Error: {response.status_code}")
        
except Exception as e:
    print(f"❌ Connection Error: {e}")

# Test the actual code review functionality
print("\n🧪 Testing Code Review with OpenAI CrewAI...")

test_code = """# Simple Python program to sort numbers
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()
print("Sorted list:", numbersss)
"""

try:
    print("📤 Sending code review request...")
    response = requests.post(
        "http://127.0.0.1:8000/api/review",
        json={
            "code": test_code,
            "language": "python"
        },
        timeout=60  # Longer timeout for CrewAI processing
    )
    
    print(f"📥 Response Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Review Success: {result.get('success')}")
        print(f"🔍 Issues Found: {len(result.get('issues', []))}")
        
        # Display all issues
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
        
        # Check if variable typo was detected
        found_typo = any("numbersss" in str(issue).lower() or 
                        ("variable" in str(issue).lower() and "typo" in str(issue).lower())
                        for issue in result.get('issues', []))
        
        if found_typo:
            print("🎉 SUCCESS! OpenAI CrewAI detected the variable name typo!")
        else:
            print("⚠️ Variable name typo not detected")
        
        # Check if it's using CrewAI
        summary = result.get('summary', {})
        recommendations = summary.get('recommendations', [])
        if any('crewai' in str(rec).lower() for rec in recommendations):
            print("🤖 ✅ Using CrewAI Multi-Agent System with OpenAI!")
        else:
            print("⚠️ Using fallback system")
            
        print(f"📊 Overall Quality: {summary.get('overall_quality', 'N/A')}")
        
    else:
        print(f"❌ Review Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Review Failed: {e}")
    import traceback
    traceback.print_exc()

print("\n🎯 Test completed!")
