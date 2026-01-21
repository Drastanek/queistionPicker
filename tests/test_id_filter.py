"""
Test the new question ID-based filtering
"""
from core import QuestionPicker

def test_id_filtering():
    picker = QuestionPicker()
    
    print("=" * 60)
    print("Testing Question ID-based Filtering")
    print("=" * 60)
    
    # Get TZI category questions
    tzi_questions = [q for q in picker.questions if q.category == "TZI"]
    print(f"\nTotal TZI questions: {len(tzi_questions)}")
    
    # Select only questions 5-10
    selected_ids = {f"tzi_{i}" for i in range(5, 11)}
    print(f"\nSelected IDs: {selected_ids}")
    
    # Test selection
    print("\nPicking 10 random questions from TZI 5-10:")
    for i in range(10):
        question = picker.pick_random_question_by_ids({"TZI"}, selected_ids)
        if question:
            print(f"  {i+1}. {question.id} - Q{question.number}")
            if question.id not in selected_ids:
                print(f"     ✗ ERROR: {question.id} not in selected set!")
        else:
            print(f"  {i+1}. No question found")
    
    # Test with IKT (which has different ID format)
    ikt_questions = [q for q in picker.questions if q.category == "IKT"][:10]
    ikt_ids = {q.id for q in ikt_questions}
    
    print(f"\n\nTesting IKT category (first 10 questions):")
    print(f"Selected IDs: {ikt_ids}")
    
    print("\nPicking 5 random questions from IKT subset:")
    for i in range(5):
        question = picker.pick_random_question_by_ids({"IKT"}, ikt_ids)
        if question:
            print(f"  {i+1}. {question.id} - Q{question.number}")
            if question.id not in ikt_ids:
                print(f"     ✗ ERROR: {question.id} not in selected set!")
    
    # Test with all questions (no filter)
    print("\n\nTesting with no filter (all TZI questions):")
    for i in range(3):
        question = picker.pick_random_question_by_ids({"TZI"}, None)
        if question:
            print(f"  {i+1}. {question.id} - Q{question.number}")
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_id_filtering()
