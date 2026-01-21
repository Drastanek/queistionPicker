"""
Data storage - loading and saving to JSON files
"""
import json
from pathlib import Path
from typing import List, Dict, Tuple
from tkinter import messagebox
from models import Question, QuestionState


class Storage:
    """Manages saving and loading data"""
    
    def __init__(self, questions_file: Path, state_file: Path):
        self.questions_file = questions_file
        self.state_file = state_file
    
    @staticmethod
    def ensure_files_exist(questions_file: Path, state_file: Path) -> None:
        """Ensure files exist, create empty ones if they don't"""
        if not questions_file.exists():
            with open(questions_file, 'w', encoding='utf-8') as f:
                json.dump({'questions': []}, f, ensure_ascii=False, indent=2)
        
        if not state_file.exists():
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'question_states': {},
                    'selected_categories': [],
                    'selected_question_ids': {}
                }, f, ensure_ascii=False, indent=2)
    
    def load_questions(self) -> List[Question]:
        """Load questions from JSON file"""
        try:
            with open(self.questions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                questions_data = data.get('questions', [])
                return [Question.from_dict(q) for q in questions_data]
        except FileNotFoundError:
            messagebox.showerror("Error", f"File {self.questions_file} not found")
            return []
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Error loading questions")
            return []
    
    def save_questions(self, questions: List[Question]) -> None:
        """Save questions to JSON"""
        try:
            data = {
                'questions': [q.to_dict() for q in questions]
            }
            with open(self.questions_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Error saving questions: {e}")
    
    def load_state(self) -> Tuple[Dict[str, QuestionState], Dict]:
        """Load question rating state and user selection"""
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                states_data = data.get('question_states', {})
                question_states = {
                    qid: QuestionState.from_dict(state_data)
                    for qid, state_data in states_data.items()
                }
                
                user_selection = {
                    'selected_categories': set(data.get('selected_categories', [])),
                    'selected_question_ids': {
                        cat: set(ids) for cat, ids in data.get('selected_question_ids', {}).items()
                    }
                }
                
                return question_states, user_selection
        except FileNotFoundError:
            self.save_state({}, {'selected_categories': set(), 'selected_question_ids': {}})
            return {}, {'selected_categories': set(), 'selected_question_ids': {}}
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Error loading state")
            return {}, {'selected_categories': set(), 'selected_question_ids': {}}
    
    def save_state(self, question_states: Dict[str, QuestionState], user_selection: Dict = None) -> None:
        """Save question rating state and user selection"""
        try:
            data = {
                'question_states': {
                    qid: state.to_dict()
                    for qid, state in question_states.items()
                }
            }
            
            if user_selection:
                data['selected_categories'] = list(user_selection.get('selected_categories', set()))
                data['selected_question_ids'] = {
                    cat: list(ids) for cat, ids in user_selection.get('selected_question_ids', {}).items()
                }
            
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Error saving: {e}")
