"""
Test script for question number filtering feature
"""
from core import QuestionPicker

def test_question_filtering():
    """Test the question number filtering"""
    picker = QuestionPicker()
    
    print("=" * 60)
    print("Testing Question Number Filtering")
    print("=" * 60)
    
    # Get all categories
    categories = picker.get_all_categories()
    print(f"\nAvailable categories: {categories}")
    
    # Get all questions in first category
    if categories:
        first_category = categories[0]
        category_questions = [q for q in picker.questions if q.category == first_category]
        print(f"\nQuestions in {first_category}:")
        for q in sorted(category_questions, key=lambda x: x.number):
            print(f"  {q.number}: {q.description[:50]}...")
        
        # Test 1: Select all questions
        print("\n" + "-" * 60)
        print("Test 1: Select all questions from", first_category)
        selected = {first_category}
        question = picker.pick_random_question(selected, None)
        if question:
            print(f"  ✓ Selected: {question.category} - Q{question.number}")
        
        # Test 2: Select specific range (5-8)
        print("\n" + "-" * 60)
        print("Test 2: Select only questions 5-8 from", first_category)
        filters = {first_category: {5, 6, 7, 8}}
        for i in range(3):
            question = picker.pick_random_question(selected, filters)
            if question:
                print(f"  ✓ Selected: {question.category} - Q{question.number}")
                if question.number not in {5, 6, 7, 8}:
                    print(f"    ✗ ERROR: Question {question.number} not in range 5-8!")
        
        # Test 3: Select specific numbers (1, 3, 5)
        print("\n" + "-" * 60)
        print("Test 3: Select only questions 1, 3, 5 from", first_category)
        filters = {first_category: {1, 3, 5}}
        for i in range(3):
            question = picker.pick_random_question(selected, filters)
            if question:
                print(f"  ✓ Selected: {question.category} - Q{question.number}")
                if question.number not in {1, 3, 5}:
                    print(f"    ✗ ERROR: Question {question.number} not in {1, 3, 5}!")
        
        # Test 4: Multiple categories with different filters
        if len(categories) >= 2:
            print("\n" + "-" * 60)
            print("Test 4: Multiple categories with different filters")
            cat1, cat2 = categories[0], categories[1]
            selected = {cat1, cat2}
            filters = {
                cat1: {1, 2, 3},
                cat2: {5, 6}
            }
            print(f"  {cat1}: only Q1, Q2, Q3")
            print(f"  {cat2}: only Q5, Q6")
            
            for i in range(5):
                question = picker.pick_random_question(selected, filters)
                if question:
                    print(f"  ✓ Selected: {question.category} - Q{question.number}")
                    if question.category == cat1 and question.number not in {1, 2, 3}:
                        print(f"    ✗ ERROR: {cat1} Q{question.number} not in {1, 2, 3}!")
                    elif question.category == cat2 and question.number not in {5, 6}:
                        print(f"    ✗ ERROR: {cat2} Q{question.number} not in {5, 6}!")
    
    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_question_filtering()
