"""
Test question sorting
"""
from core import QuestionPicker
from gui.question_selector import QuestionSelectorDialog

def test_sorting():
    picker = QuestionPicker()
    
    print("=" * 60)
    print("Testing Question Sorting")
    print("=" * 60)
    
    # Test TZI (simple numbers)
    tzi_questions = [q for q in picker.questions if q.category == "TZI"]
    print(f"\nTZI Questions (simple numbers):")
    sorted_tzi = sorted(tzi_questions, key=QuestionSelectorDialog._sort_key)
    for q in sorted_tzi[:15]:
        print(f"  Q{q.number}")
    
    # Test IKT (prefixed numbers)
    ikt_questions = [q for q in picker.questions if q.category == "IKT"]
    print(f"\nIKT Questions (prefixed numbers):")
    sorted_ikt = sorted(ikt_questions, key=QuestionSelectorDialog._sort_key)
    for q in sorted_ikt[:20]:
        print(f"  Q{q.number}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_sorting()
