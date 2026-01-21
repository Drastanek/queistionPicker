import pytest
import json
import tempfile
from pathlib import Path
from core.question_picker import QuestionPicker
from gui.rating_table import get_rating_description


@pytest.fixture
def setup_test_environment():
    """Set up complete test environment"""
    temp_dir = tempfile.mkdtemp()
    questions_file = Path(temp_dir) / "questions_data.json"
    state_file = Path(temp_dir) / "state.json"
    
    test_questions = {
        "questions": [
            {
                "id": "tzi_1",
                "category": "TZI",
                "number": 1,
                "description": "Define the concept of algorithm and explain its basic properties."
            },
            {
                "id": "tzi_2",
                "category": "TZI",
                "number": 2,
                "description": "Explain time complexity of an algorithm and describe O notation."
            },
            {
                "id": "tzi_3",
                "category": "TZI",
                "number": 3,
                "description": "Describe basic sorting algorithms and their complexities."
            },
            {
                "id": "ikt_1",
                "category": "IKT",
                "number": 1,
                "description": "Explain the TCP/IP model and its layers."
            },
            {
                "id": "ikt_2",
                "category": "IKT",
                "number": 2,
                "description": "Co je to DNS a jak funguje?"
            },
            {
                "id": "profilace_1",
                "category": "Profilace",
                "number": 1,
                "description": "Explain the principles of object-oriented programming."
            }
        ]
    }
    
    with open(questions_file, 'w', encoding='utf-8') as f:
        json.dump(test_questions, f)
    
    picker = QuestionPicker(data_dir=temp_dir)
    
    yield picker, questions_file, state_file
    
    # Cleanup
    questions_file.unlink(missing_ok=True)
    state_file.unlink(missing_ok=True)


class TestIntegrationBasicWorkflow:
    """Test basic application workflow"""
    
    def test_complete_question_lifecycle(self, setup_test_environment):
        """Test complete question lifecycle"""
        picker, _, _ = setup_test_environment
        
        # 1. Select question
        question = picker.pick_random_question({'TZI'})
        assert question is not None
        question_id = question.id
        
        # 2. Answer and rate first time - don't know
        picker.add_rating(question_id, 0, time_seconds=180)
        state = picker.get_question_state(question_id)
        assert len(state.ratings) == 1
        assert state.last_rating == 0
        
        # 3. Answer second time - slightly better
        picker.add_rating(question_id, 3, time_seconds=150)
        state = picker.get_question_state(question_id)
        assert len(state.ratings) == 2
        assert state.last_rating == 3
        
        # 4. Answer third time - solid knowledge
        picker.add_rating(question_id, 7, time_seconds=120)
        state = picker.get_question_state(question_id)
        assert len(state.ratings) == 3
        assert state.last_rating == 7
        
        # 5. Verify that times improve
        times = [r.time_seconds for r in state.ratings]
        assert times[0] > times[1] > times[2]
        
        # 6. Verify that ratings improve
        ratings = [r.rating for r in state.ratings]
        assert ratings[0] < ratings[1] < ratings[2]
    
    def test_multiple_questions_workflow(self, setup_test_environment):
        """Test working with multiple questions"""
        picker, _, _ = setup_test_environment
        
        # Rate multiple questions
        picker.add_rating('tzi_1', 2)
        picker.add_rating('tzi_2', 8)
        picker.add_rating('ikt_1', 5)
        
        # Verify each has its own rating
        assert picker.get_question_state('tzi_1').last_rating == 2
        assert picker.get_question_state('tzi_2').last_rating == 8
        assert picker.get_question_state('ikt_1').last_rating == 5
        
        # Verify weights
        weight_tzi_1 = picker.calculate_weight('tzi_1')  # Rating 2 -> weight 9
        weight_tzi_2 = picker.calculate_weight('tzi_2')  # Rating 8 -> weight 3
        
        assert weight_tzi_1 > weight_tzi_2  # Poorly rated has higher weight
    
    def test_persistence_workflow(self, setup_test_environment):
        """Test data persistence between restarts"""
        picker, questions_file, state_file = setup_test_environment
        temp_dir = questions_file.parent
        
        # Rate questions
        picker.add_rating('tzi_1', 5, time_seconds=100)
        picker.add_rating('tzi_1', 7, time_seconds=90)
        picker.save_state()
        
        # Simulate restart - create new picker
        new_picker = QuestionPicker(data_dir=temp_dir)
        
        # Verify data persisted
        state = new_picker.get_question_state('tzi_1')
        assert len(state.ratings) == 2
        assert state.last_rating == 7
        assert state.ratings[0].rating == 5
        assert state.ratings[1].rating == 7


class TestIntegrationWeightedSelection:
    """Test weighted question selection"""
    
    def test_weighted_selection_prefers_low_ratings(self, setup_test_environment):
        """Test that system prefers questions with low ratings"""
        picker, _, _ = setup_test_environment
        
        # Rate questions differently
        picker.add_rating('tzi_1', 0)  # Don't know - high weight
        picker.add_rating('tzi_2', 10)  # Know it - low weight
        picker.add_rating('tzi_3', 5)  # Medium
        
        # Select 100 questions and count frequencies
        selections = {'tzi_1': 0, 'tzi_2': 0, 'tzi_3': 0}
        for _ in range(100):
            question = picker.pick_random_question({'TZI'})
            selections[question.id] += 1
        
        # tzi_1 (rating 0) should be selected most often
        assert selections['tzi_1'] > selections['tzi_2']
        assert selections['tzi_1'] > selections['tzi_3']
        
        # tzi_2 (rating 10) should be selected least often
        assert selections['tzi_2'] < selections['tzi_1']
    
    def test_learning_progress_changes_weights(self, setup_test_environment):
        """Test that weights change with learning progress"""
        picker, _, _ = setup_test_environment
        
        question_id = 'tzi_1'
        
        # Beginning - don't know
        picker.add_rating(question_id, 0)
        initial_weight = picker.calculate_weight(question_id)
        
        # Progress - partially know
        picker.add_rating(question_id, 5)
        mid_weight = picker.calculate_weight(question_id)
        
        # Master it
        picker.add_rating(question_id, 10)
        final_weight = picker.calculate_weight(question_id)
        
        # Weight should decrease with increasing rating
        assert initial_weight > mid_weight > final_weight


class TestIntegrationCategoryManagement:
    """Test category management"""
    
    def test_add_question_creates_new_category(self, setup_test_environment):
        """Test adding question in new category"""
        picker, _, _ = setup_test_environment
        
        initial_categories = picker.get_all_categories()
        assert 'Nová Kategorie' not in initial_categories
        
        # Add question in new category
        success, _ = picker.add_question('Nová Kategorie', 1, 'Test otázka')
        assert success
        
        new_categories = picker.get_all_categories()
        assert 'Nová Kategorie' in new_categories
        assert len(new_categories) == len(initial_categories) + 1
    
    def test_remove_last_question_from_category(self, setup_test_environment):
        """Test removing last question from category"""
        picker, _, _ = setup_test_environment
        
        # Add category with one question
        picker.add_question('Temporary', 1, 'Temporary question')
        assert 'Temporary' in picker.get_all_categories()
        
        # Find ID of new question
        temp_question = [q for q in picker.questions if q.category == 'Temporary'][0]
        
        # Remove it
        picker.remove_question(temp_question.id)
        
        # Category should not exist
        assert 'Temporary' not in picker.get_all_categories()
    
    def test_filter_questions_by_multiple_categories(self, setup_test_environment):
        """Test filtering questions by multiple categories"""
        picker, _, _ = setup_test_environment
        
        # Select 50 questions from multiple categories
        selected_categories = {'TZI', 'IKT'}
        for _ in range(50):
            question = picker.pick_random_question(selected_categories)
            assert question.category in selected_categories


class TestIntegrationRatingSystem:
    """Test rating system"""
    
    def test_rating_with_descriptions(self, setup_test_environment):
        """Test rating integration with descriptions"""
        picker, _, _ = setup_test_environment
        
        # Rate with different levels
        test_cases = [
            (0, 'Tabula rasa'),
            (1, 'Tušení souvislostí'),
            (3, 'Povrchní znalost'),
            (5, 'Základní přehled'),
            (7, 'Solidní znalost'),
            (9, 'Velmi dobrá znalost'),
            (10, 'Expert (Mastery)')
        ]
        
        for rating, expected_level in test_cases:
            desc = get_rating_description(rating)
            assert desc is not None
            assert desc['level'] == expected_level
    
    def test_rating_statistics(self, setup_test_environment):
        """Test rating statistics"""
        picker, _, _ = setup_test_environment
        
        question_id = 'tzi_1'
        
        # Add several ratings
        ratings_to_add = [2, 4, 6, 8, 9]
        for rating in ratings_to_add:
            picker.add_rating(question_id, rating)
        
        state = picker.get_question_state(question_id)
        ratings = [r.rating for r in state.ratings]
        
        # Verify statistics
        assert len(ratings) == 5
        assert min(ratings) == 2
        assert max(ratings) == 9
        assert sum(ratings) / len(ratings) == 5.8  # Average
    
    def test_time_statistics(self, setup_test_environment):
        """Test time statistics"""
        picker, _, _ = setup_test_environment
        
        question_id = 'tzi_1'
        
        # Add ratings with times
        times = [180, 150, 120, 100, 90]
        for i, time_sec in enumerate(times):
            picker.add_rating(question_id, 5 + i, time_seconds=time_sec)
        
        state = picker.get_question_state(question_id)
        recorded_times = [r.time_seconds for r in state.ratings]
        
        # Verify that times decrease (improvement)
        assert recorded_times == sorted(recorded_times, reverse=True)
        
        # Average time
        avg_time = sum(recorded_times) / len(recorded_times)
        assert avg_time == 128.0


class TestIntegrationDataIntegrity:
    """Test data integrity"""
    
    def test_concurrent_rating_updates(self, setup_test_environment):
        """Test consecutive rating updates"""
        picker, _, _ = setup_test_environment
        
        question_id = 'tzi_1'
        
        # Add ratings in quick succession
        for i in range(20):
            picker.add_rating(question_id, i % 11)
        
        state = picker.get_question_state(question_id)
        assert len(state.ratings) == 20
        
        # Verify all ratings are preserved
        ratings = [r.rating for r in state.ratings]
        assert len(ratings) == 20
    
    def test_state_consistency_after_question_removal(self, setup_test_environment):
        """Test state consistency after question removal"""
        picker, _, _ = setup_test_environment
        
        # Rate question
        picker.add_rating('tzi_1', 7)
        picker.add_rating('tzi_2', 8)
        
        # Remove one question
        picker.remove_question('tzi_1')
        
        # Verify second question's state remained
        assert 'tzi_1' not in picker.question_states
        assert picker.get_question_state('tzi_2').last_rating == 8
    
    def test_save_and_load_preserves_all_data(self, setup_test_environment):
        """Test that save and load preserves all data"""
        picker, questions_file, state_file = setup_test_environment
        temp_dir = questions_file.parent
        
        # Create complex state
        picker.add_rating('tzi_1', 3, time_seconds=150)
        picker.add_rating('tzi_1', 5, time_seconds=120)
        picker.add_rating('ikt_1', 8, time_seconds=90)
        
        picker.save_state()
        picker.save_questions()
        
        # Load into new picker
        new_picker = QuestionPicker(data_dir=temp_dir)
        
        # Verify all data
        state_tzi_1 = new_picker.get_question_state('tzi_1')
        assert len(state_tzi_1.ratings) == 2
        assert state_tzi_1.ratings[0].rating == 3
        assert state_tzi_1.ratings[0].time_seconds == 150
        assert state_tzi_1.ratings[1].rating == 5
        assert state_tzi_1.ratings[1].time_seconds == 120
        
        state_ikt_1 = new_picker.get_question_state('ikt_1')
        assert state_ikt_1.last_rating == 8


class TestIntegrationEdgeCases:
    """Test edge cases"""
    
    def test_empty_application_state(self, setup_test_environment):
        """Test application in empty state"""
        picker, questions_file, state_file = setup_test_environment
        
        # Delete all questions
        picker.questions = []
        picker.save_questions()
        
        # Reload
        picker.load_questions()
        
        assert len(picker.questions) == 0
        assert picker.pick_random_question({'TZI'}) is None
        assert picker.get_all_categories() == []
    
    def test_rating_same_question_multiple_times_same_day(self, setup_test_environment):
        """Test repeated rating of same question"""
        picker, _, _ = setup_test_environment
        
        question_id = 'tzi_1'
        
        # Rate 10 times in succession
        for i in range(10):
            picker.add_rating(question_id, (i * 2) % 11, time_seconds=100 - i*5)
        
        state = picker.get_question_state(question_id)
        assert len(state.ratings) == 10
        
        # Verify all ratings were saved (timestamps may be duplicates when executed quickly)
        timestamps = [r.timestamp for r in state.ratings]
        assert len(timestamps) == 10
    
    def test_very_long_question_description(self, setup_test_environment):
        """Test question with very long description"""
        picker, _, _ = setup_test_environment
        
        long_description = "A" * 1000  # 1000 characters
        success, _ = picker.add_question('Test', 999, long_description)
        
        assert success
        added_question = [q for q in picker.questions if q.number == 999][0]
        assert len(added_question.description) == 1000
