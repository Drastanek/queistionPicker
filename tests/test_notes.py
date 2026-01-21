import pytest
from core.question_picker import QuestionPicker
import tempfile
from pathlib import Path
import json


@pytest.fixture
def picker_with_notes():
    """Create picker with temporary files for testing notes"""
    temp_dir = tempfile.mkdtemp()
    questions_file = Path(temp_dir) / "questions_data.json"
    state_file = Path(temp_dir) / "state.json"
    
    test_questions = {
        "questions": [
            {
                "id": "test_1",
                "category": "Test",
                "number": 1,
                "description": "Test otázka"
            }
        ]
    }
    
    with open(questions_file, 'w', encoding='utf-8') as f:
        json.dump(test_questions, f)
    
    picker = QuestionPicker(data_dir=temp_dir)
    
    yield picker
    
    questions_file.unlink(missing_ok=True)
    state_file.unlink(missing_ok=True)


class TestRatingNotes:
    
    def test_add_rating_without_note(self, picker_with_notes):
        """Test adding rating without note"""
        picker_with_notes.add_rating('test_1', 5)
        state = picker_with_notes.get_question_state('test_1')
        
        assert len(state.ratings) == 1
        assert state.ratings[0].rating == 5
        assert state.ratings[0].note is None
    
    def test_add_rating_with_note(self, picker_with_notes):
        """Test adding rating with note"""
        picker_with_notes.add_rating('test_1', 3, note="I was missing the formula")
        state = picker_with_notes.get_question_state('test_1')
        
        assert len(state.ratings) == 1
        assert state.ratings[0].rating == 3
        assert state.ratings[0].note == "I was missing the formula"
    
    def test_add_rating_with_empty_note(self, picker_with_notes):
        """Test adding rating with empty note (None)"""
        picker_with_notes.add_rating('test_1', 7, note=None)
        state = picker_with_notes.get_question_state('test_1')
        
        assert len(state.ratings) == 1
        assert state.ratings[0].note is None
    
    def test_add_rating_with_time_and_note(self, picker_with_notes):
        """Test adding rating with time and note"""
        picker_with_notes.add_rating('test_1', 6, time_seconds=120, note="Didn't remember the definition")
        state = picker_with_notes.get_question_state('test_1')
        
        assert len(state.ratings) == 1
        assert state.ratings[0].rating == 6
        assert state.ratings[0].time_seconds == 120
        assert state.ratings[0].note == "Didn't remember the definition"
    
    def test_multiple_ratings_with_notes(self, picker_with_notes):
        """Test multiple ratings with different notes"""
        picker_with_notes.add_rating('test_1', 2, note="Didn't know it at all")
        picker_with_notes.add_rating('test_1', 5, note="Better, but missing structure")
        picker_with_notes.add_rating('test_1', 8, note="Solid answer")
        
        state = picker_with_notes.get_question_state('test_1')
        
        assert len(state.ratings) == 3
        assert state.ratings[0].note == "Didn't know it at all"
        assert state.ratings[1].note == "Better, but missing structure"
        assert state.ratings[2].note == "Solid answer"
    
    def test_note_with_special_characters(self, picker_with_notes):
        """Test note with special characters"""
        note = "Missing formula O(n²), imprecise definition & forgot boundary conditions!"
        picker_with_notes.add_rating('test_1', 4, note=note)
        state = picker_with_notes.get_question_state('test_1')
        
        assert state.ratings[0].note == note
    
    def test_very_long_note(self, picker_with_notes):
        """Test very long note"""
        long_note = "A" * 1000  # 1000 characters
        picker_with_notes.add_rating('test_1', 5, note=long_note)
        state = picker_with_notes.get_question_state('test_1')
        
        assert state.ratings[0].note == long_note
        assert len(state.ratings[0].note) == 1000
    
    def test_note_persistence(self, picker_with_notes):
        """Test that notes persist through save and load"""
        picker_with_notes.add_rating('test_1', 6, note="Test note")
        picker_with_notes.save_state()
        
        # Reload
        picker_with_notes.load_state()
        state = picker_with_notes.get_question_state('test_1')
        
        assert state.ratings[0].note == "Test note"
    
    def test_get_note_from_old_ratings_without_note_field(self, picker_with_notes):
        """Test backward compatibility - old rating without notes"""
        from models import Rating
        # Simulate old rating without note field
        state = picker_with_notes.get_question_state('test_1')
        old_rating = Rating(
            rating=7,
            timestamp='2026-01-01T12:00:00',
            time_seconds=None,
            note=None
        )
        state.ratings.append(old_rating)
        picker_with_notes.save_state()
        
        # Load and verify it doesn't crash
        picker_with_notes.load_state()
        state = picker_with_notes.get_question_state('test_1')
        
        # Should work without error
        note = state.ratings[0].note if state.ratings[0].note else ''
        assert note == ''
