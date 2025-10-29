#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.app.lightweight_groq_review import LightweightGroqReviewer

print("🧪 Testing LightweightGroqReviewer directly...")

test_code = """# Simple Python program to sort numbers
numbers = [5, 2, 9, 1, 7, 3]
numbers.sort()
print("Sorted list:", numbersss)
"""

try:
    reviewer = LightweightGroqReviewer()
    print("✅ LightweightGroqReviewer created")
    
    result = reviewer.review_code(test_code, "python")
    print("✅ Review completed!")
    
    print(f"\nResults:")
    print(f"Issues: {len(result.get('issues', []))}")
    for issue in result.get('issues', []):
        print(f"  - {issue.get('type')}: {issue.get('message')}")
    
    print(f"Optimizations: {len(result.get('optimizations', []))}")
    print(f"Quality: {result.get('summary', {}).get('overall_quality', 'N/A')}")
    
    # Check if variable typo was detected
    found_typo = any("numbersss" in str(issue).lower() or "variable" in str(issue).lower() 
                    for issue in result.get('issues', []))
    if found_typo:
        print("\n🎉 SUCCESS! Variable name typo detected!")
    else:
        print("\n⚠️ Variable name typo not detected")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
