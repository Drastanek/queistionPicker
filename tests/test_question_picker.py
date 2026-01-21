import pytest
import json
import tempfile
from pathlib import Path
from datetime import datetime
from core.question_picker import QuestionPicker


@pytest.fixture
def temp_files():
    """Create temporary files for tests"""
    temp_dir = tempfile.mkdtemp()
    questions_file = Path(temp_dir) / "questions_data.json"
    state_file = Path(temp_dir) / "state.json"
    
    test_questions = {
        "questions": [
            {
                "id": "tzi_1",
                "category": "TZI",
                "number": 1,
                "description": "Co je to algoritmus?"
            },
            {
                "id": "tzi_2",
                "category": "TZI",
                "number": 2,
                "description": "Explain time complexity."
            },
            {
                "id": "ikt_1",
                "category": "IKT",
                "number": 1,
                "description": "Co je to TCP/IP?"
            }
        ]
    }
    
    with open(questions_file, 'w', encoding='utf-8') as f:
        json.dump(test_questions, f)
    
    yield questions_file, state_file
    
    # Cleanup
    questions_file.unlink(missing_ok=True)
    state_file.unlink(missing_ok=True)


@pytest.fixture
def picker(temp_files):
    """Create QuestionPicker instance with temporary files"""
    questions_file, state_file = temp_files
    picker = QuestionPicker(data_dir=questions_file.parent)
    return picker


class TestQuestionPicker:
    
    def test_load_questions(self, picker):
        """Test loading questions from file"""
        assert len(picker.questions) == 3
        assert picker.questions[0].id == 'tzi_1'
        assert picker.questions[0].category == 'TZI'
    
    def test_load_state_empty(self, picker):
        """Test loading empty state"""
        assert picker.question_states == {}
    
    def test_save_and_load_state(self, picker):
        """Test saving and loading state"""
        picker.add_rating('tzi_1', 7)
        picker.save_state()
        
        picker.load_state()
        state = picker.get_question_state('tzi_1')
        assert state.last_rating == 7
        assert len(state.ratings) == 1
    
    def test_get_question_state_new(self, picker):
        """Test getting state of new question"""
        state = picker.get_question_state('new_question')
        assert state.ratings == []
        assert state.last_rating is None
    
    def test_add_rating(self, picker):
        """Test adding rating"""
        picker.add_rating('tzi_1', 5)
        state = picker.get_question_state('tzi_1')
        
        assert state.last_rating == 5
        assert len(state.ratings) == 1
        assert state.ratings[0].rating == 5
        assert state.ratings[0].timestamp is not None
    
    def test_add_rating_with_time(self, picker):
        """Test adding rating with time"""
        picker.add_rating('tzi_1', 8, time_seconds=120.5)
        state = picker.get_question_state('tzi_1')
        
        assert state.ratings[0].time_seconds == 120.5
    
    def test_add_multiple_ratings(self, picker):
        """Test adding multiple ratings"""
        picker.add_rating('tzi_1', 3)
        picker.add_rating('tzi_1', 5)
        picker.add_rating('tzi_1', 8)
        
        state = picker.get_question_state('tzi_1')
        assert len(state.ratings) == 3
        assert state.last_rating == 8
        assert state.ratings[0].rating == 3
        assert state.ratings[2].rating == 8
    
    def test_calculate_weight_no_rating(self, picker):
        """Test weight for unrated question"""
        weight = picker.calculate_weight('tzi_1')
        assert weight == 6.0  # Medium weight
    
    def test_calculate_weight_low_rating(self, picker):
        """Test weight for low rating (don't know)"""
        picker.add_rating('tzi_1', 0)
        weight = picker.calculate_weight('tzi_1')
        assert weight == 11.0  # Highest weight
    
    def test_calculate_weight_high_rating(self, picker):
        """Test weight for high rating (know it)"""
        picker.add_rating('tzi_1', 10)
        weight = picker.calculate_weight('tzi_1')
        assert weight == 1.0  # Lowest weight
    
    def test_calculate_weight_medium_rating(self, picker):
        """Test weight for medium rating"""
        picker.add_rating('tzi_1', 5)
        weight = picker.calculate_weight('tzi_1')
        assert weight == 6.0
    
    def test_get_all_categories(self, picker):
        """Test getting all categories"""
        categories = picker.get_all_categories()
        assert len(categories) == 2
        assert 'TZI' in categories
        assert 'IKT' in categories
        assert categories == sorted(categories)  # Verify sorting
    
    def test_pick_random_question_single_category(self, picker):
        """Test selecting question from single category"""
        question = picker.pick_random_question({'TZI'})
        assert question is not None
        assert question.category == 'TZI'
    
    def test_pick_random_question_multiple_categories(self, picker):
        """Test selecting question from multiple categories"""
        question = picker.pick_random_question({'TZI', 'IKT'})
        assert question is not None
        assert question.category in ['TZI', 'IKT']
    
    def test_pick_random_question_no_categories(self, picker):
        """Test selection without selected categories"""
        question = picker.pick_random_question(set())
        assert question is None
    
    def test_pick_random_question_nonexistent_category(self, picker):
        """Test selection from non-existent category"""
        question = picker.pick_random_question({'Neexistující'})
        assert question is None
    
    def test_pick_random_question_with_weights(self, picker):
        """Test that weights influence selection"""
        # Set ratings so tzi_1 has high weight
        picker.add_rating('tzi_1', 0)  # Weight 11
        picker.add_rating('tzi_2', 10)  # Weight 1
        
        # Select 100 questions and count how many times tzi_1 was selected
        tzi_1_count = 0
        for _ in range(100):
            question = picker.pick_random_question({'TZI'})
            if question.id == 'tzi_1':
                tzi_1_count += 1
        
        # tzi_1 should be selected much more often (expect > 80%)
        assert tzi_1_count > 80
    
    def test_add_question(self, picker):
        """Test adding new question"""
        success, message = picker.add_question('Profilace', 1, 'Nová otázka')
        
        assert success is True
        assert len(picker.questions) == 4
        assert picker.questions[-1].category == 'Profilace'
        assert picker.questions[-1].description == 'Nová otázka'
    
    def test_add_duplicate_question(self, picker):
        """Test adding duplicate question"""
        picker.add_question('TZI', 1, 'Test')
        success, message = picker.add_question('TZI', 1, 'Test duplicitní')
        
        assert success is False
        assert 'existuje' in message.lower()
    
    def test_remove_question(self, picker):
        """Test removing question"""
        initial_count = len(picker.questions)
        picker.remove_question('tzi_1')
        
        assert len(picker.questions) == initial_count - 1
        assert not any(q.id == 'tzi_1' for q in picker.questions)
    
    def test_remove_question_with_state(self, picker):
        """Test removing question including its state"""
        picker.add_rating('tzi_1', 7)
        picker.remove_question('tzi_1')
        
        assert 'tzi_1' not in picker.question_states
    
    def test_save_questions(self, picker, temp_files):
        """Test saving questions to file"""
        picker.add_question('Nová', 1, 'Test otázka')
        picker.save_questions()
        
        # Load from file
        questions_file, _ = temp_files
        with open(questions_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        assert len(data['questions']) == 4
    
    def test_rating_timestamp_format(self, picker):
        """Test correct timestamp format"""
        picker.add_rating('tzi_1', 5)
        state = picker.get_question_state('tzi_1')
        timestamp = state.ratings[0].timestamp
        
        # Verify timestamp is valid ISO format
        dt = datetime.fromisoformat(timestamp)
        assert isinstance(dt, datetime)
    
    def test_question_id_generation(self, picker):
        """Test question ID generation"""
        success, _ = picker.add_question('Velmi Dlouhý Název Kategorie', 5, 'Test')
        
        # Check that ID is generated correctly
        new_question = picker.questions[-1]
        assert new_question.id.startswith('velmi_dlou')  # First 10 characters
        assert '_5' in new_question.id


class TestQuestionPickerEdgeCases:
    
    def test_empty_questions_file(self, temp_files):
        """Test working with empty questions file"""
        questions_file, state_file = temp_files
        temp_dir = questions_file.parent
        
        # Clear file
        with open(questions_file, 'w', encoding='utf-8') as f:
            json.dump({'questions': []}, f)
        
        picker = QuestionPicker(data_dir=temp_dir)
        
        assert len(picker.questions) == 0
        assert picker.get_all_categories() == []
    
    def test_corrupted_state_file(self, picker, temp_files):
        """Test recovery from corrupted state file"""
        _, state_file = temp_files
        
        # Create corrupted JSON
        with open(state_file, 'w') as f:
            f.write("{invalid json")
        
        # Should fallback to empty state
        picker.load_state()
        assert picker.question_states == {}
    
    def test_rating_bounds(self, picker):
        """Test rating boundary values"""
        picker.add_rating('tzi_1', 0)
        assert picker.get_question_state('tzi_1').last_rating == 0
        
        picker.add_rating('tzi_1', 10)
        assert picker.get_question_state('tzi_1').last_rating == 10
    
    def test_negative_time(self, picker):
        """Test negative time (edge case)"""
        picker.add_rating('tzi_1', 5, time_seconds=-1)
        state = picker.get_question_state('tzi_1')
        assert state.ratings[0].time_seconds == -1
    
    def test_very_large_number_of_ratings(self, picker):
        """Test large number of ratings"""
        for i in range(1000):
            picker.add_rating('tzi_1', i % 11)
        
        state = picker.get_question_state('tzi_1')
        assert len(state.ratings) == 1000
        assert state.last_rating == 999 % 11
