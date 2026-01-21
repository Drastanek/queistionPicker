"""
Core logic for question selection and management
"""
import random
from typing import List, Optional, Dict, Set
from pathlib import Path
from models import Question, QuestionState
from core.storage import Storage


class QuestionPicker:
    """Main class for managing and selecting questions"""
    
    def __init__(self, data_dir: str = "data", questions_filename: str = "questions_data.json", 
                 state_filename: str = "state.json"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.questions_file = self.data_dir / questions_filename
        self.state_file = self.data_dir / state_filename
        
        Storage.ensure_files_exist(self.questions_file, self.state_file)
        
        self.storage = Storage(self.questions_file, self.state_file)
        
        self.questions: List[Question] = []
        self.question_states: Dict[str, QuestionState] = {}
        self.current_question: Optional[Question] = None
        
        self.selected_categories: Set[str] = set()
        self.selected_question_ids: Dict[str, Set[str]] = {}
        
        self.load_questions()
        self.load_state()
    
    def load_questions(self) -> None:
        """Load questions from JSON file"""
        self.questions = self.storage.load_questions()
    
    def load_state(self) -> None:
        """Load question rating state and user selection"""
        question_states, user_selection = self.storage.load_state()
        self.question_states = question_states
        self.selected_categories = user_selection.get('selected_categories', set())
        self.selected_question_ids = user_selection.get('selected_question_ids', {})
    
    def save_state(self) -> None:
        """Save question rating state and user selection"""
        user_selection = {
            'selected_categories': self.selected_categories,
            'selected_question_ids': self.selected_question_ids
        }
        self.storage.save_state(self.question_states, user_selection)
    
    def save_questions(self) -> None:
        """Save questions to JSON"""
        self.storage.save_questions(self.questions)
    
    def get_question_state(self, question_id: str) -> QuestionState:
        """Get question state (rating and history)"""
        if question_id not in self.question_states:
            self.question_states[question_id] = QuestionState()
        return self.question_states[question_id]
    
    def add_rating(self, question_id: str, rating: int, 
                   time_seconds: Optional[float] = None, 
                   note: Optional[str] = None) -> None:
        """Add rating to question including time and note"""
        state = self.get_question_state(question_id)
        state.add_rating(rating, time_seconds, note)
        self.save_state()
    
    def calculate_weight(self, question_id: str) -> float:
        """
        Calculate question weight for selection.
        Uses only the last rating (if none exists, treated as worst - 0).
        Better rating = lower chance of selection.
        Questions rated 0 (don't know) have highest weight.
        Questions rated 10 (know well) have lowest weight.
        Linear relationship between 0 and 10.
        """
        state = self.get_question_state(question_id)
        last_rating = state.last_rating
        
        if last_rating is None:
            return 11.0
        
        weight = 11 - last_rating
        return weight
    
    def pick_random_question(self, selected_categories: Set[str], 
                            category_question_filters: Optional[Dict[str, Set]] = None) -> Optional[Question]:
        """
        Pick random question with weights.
        Questions rated close to 0 or 10 have higher chance.
        
        Args:
            selected_categories: Set of categories to pick from
            category_question_filters: Dict[category -> Set[question numbers]] for filtering 
                                      specific questions in category (can contain int or str)
        """
        if not selected_categories:
            return None
        
        filtered_questions = [
            q for q in self.questions 
            if q.category in selected_categories
        ]
        
        if category_question_filters:
            filtered_questions = [
                q for q in filtered_questions
                if (q.category not in category_question_filters or 
                    self._match_question_number(q.number, category_question_filters[q.category]))
            ]
        
        if not filtered_questions:
            return None
        
        weights = [self.calculate_weight(q.id) for q in filtered_questions]
        
        selected = random.choices(filtered_questions, weights=weights, k=1)[0]
        return selected
    
    def pick_random_question_by_ids(self, selected_categories: Set[str], 
                                   selected_question_ids: Optional[Set[str]] = None) -> Optional[Question]:
        """
        Pick random question with weights based on question IDs.
        
        Args:
            selected_categories: Set of categories to pick from
            selected_question_ids: Set of question IDs to pick from (None = all)
        """
        if not selected_categories:
            return None
        
        filtered_questions = [
            q for q in self.questions 
            if q.category in selected_categories
        ]
        
        if selected_question_ids:
            filtered_questions = [
                q for q in filtered_questions
                if q.id in selected_question_ids
            ]
        
        if not filtered_questions:
            return None
        
        weights = [self.calculate_weight(q.id) for q in filtered_questions]
        
        selected = random.choices(filtered_questions, weights=weights, k=1)[0]
        return selected
    
    def _match_question_number(self, question_number, filter_set: Set) -> bool:
        """Check if question number matches any value in filter set (handles both int and str)"""
        # Try direct match
        if question_number in filter_set:
            return True
        
        # Try converting question_number to int and compare
        try:
            num_as_int = int(question_number)
            if num_as_int in filter_set:
                return True
        except (ValueError, TypeError):
            pass
        
        # Try converting question_number to string and compare
        try:
            num_as_str = str(question_number)
            if num_as_str in filter_set:
                return True
        except (ValueError, TypeError):
            pass
        
        return False
    
    def get_all_categories(self) -> List[str]:
        """Get list of all categories"""
        categories = set(q.category for q in self.questions)
        return sorted(categories)
    
    def add_question(self, category: str, number: int, description: str) -> tuple[bool, str]:
        """Add new question"""
        category_prefix = category.lower().replace(' ', '_')[:10]
        question_id = f"{category_prefix}_{number}"
        
        if any(q.id == question_id for q in self.questions):
            return False, "Question with this ID already exists"
        
        new_question = Question(
            id=question_id,
            category=category,
            number=number,
            description=description
        )
        
        self.questions.append(new_question)
        self.save_questions()
        return True, "Question was added"
    
    def remove_question(self, question_id: str) -> None:
        """Remove question"""
        self.questions = [q for q in self.questions if q.id != question_id]
        self.save_questions()
        
        if question_id in self.question_states:
            del self.question_states[question_id]
            self.save_state()
