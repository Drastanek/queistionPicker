"""
Dialog for selecting specific questions in a category
"""
import tkinter as tk
from tkinter import ttk
from typing import List, Set, Dict
import re
from models import Question


def sort_question_key(question: Question):
    """
    Create a sorting key that handles both numeric and alphanumeric question numbers.
    Examples: "1", "10", "A-1", "A-10", "B-2"
    """
    num_str = str(question.number)
    
    # Try to extract prefix and number (e.g., "A-10" -> ("A", 10))
    match = re.match(r'^([A-Za-z]+)-(\d+)$', num_str)
    if match:
        prefix = match.group(1)
        number = int(match.group(2))
        return (prefix, number)
    
    # Try to parse as pure integer (e.g., "10" -> ("", 10))
    try:
        return ("", int(num_str))
    except ValueError:
        # Fallback to string sorting
        return (num_str, 0)


class QuestionSelectorDialog:
    """Dialog for selecting questions with checkboxes"""
    
    def __init__(self, parent, category: str, questions: List[Question], 
                 preselected_ids: Set[str] = None):
        self.result = None
        self.category = category
        self.questions = sorted(questions, key=sort_question_key)
        self.question_vars: Dict[str, tk.BooleanVar] = {}
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Question Selection - {category}")
        self.dialog.geometry("700x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.preselected_ids = preselected_ids if preselected_ids else set()
        
        self.create_widgets()
        
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.dialog.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets"""
        header_frame = ttk.Frame(self.dialog, padding="10")
        header_frame.pack(fill=tk.X)
        
        ttk.Label(header_frame, text=f"Category: {self.category}", 
                 font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        ttk.Label(header_frame, text=f"Total Questions: {len(self.questions)}", 
                 font=('Arial', 10)).pack(side=tk.LEFT, padx=20)
        
        button_frame = ttk.Frame(self.dialog, padding="5")
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="✓ Select All", 
                  command=self.select_all, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="✗ Deselect All", 
                  command=self.deselect_all, width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(self.dialog, orient='horizontal').pack(fill=tk.X, pady=5)
        
        container = ttk.Frame(self.dialog)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for i, question in enumerate(self.questions):
            is_selected = (not self.preselected_ids) or (question.id in self.preselected_ids)
            
            var = tk.BooleanVar(value=is_selected)
            self.question_vars[question.id] = var
            
            q_frame = ttk.Frame(scrollable_frame)
            q_frame.pack(fill=tk.X, pady=2, padx=5)
            cb = ttk.Checkbutton(q_frame, text=f"Question {question.number}", 
                               variable=var, width=15)
            cb.pack(side=tk.LEFT, anchor=tk.W)
            
            desc_text = question.description[:80] + "..." if len(question.description) > 80 else question.description
            ttk.Label(q_frame, text=desc_text, 
                     font=('Arial', 9), foreground='#555').pack(side=tk.LEFT, padx=10)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.dialog.bind("<MouseWheel>", _on_mousewheel)
        
        bottom_frame = ttk.Frame(self.dialog, padding="10")
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        ttk.Button(bottom_frame, text="OK", command=self.ok, 
                  width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(bottom_frame, text="Cancel", command=self.cancel, 
                  width=15).pack(side=tk.RIGHT, padx=5)
        
        self.status_label = ttk.Label(bottom_frame, text="", 
                                      font=('Arial', 9), foreground='#666')
        self.status_label.pack(side=tk.LEFT)
        self.update_status()
        
        for var in self.question_vars.values():
            var.trace_add("write", lambda *args: self.update_status())
    
    def update_status(self):
        """Update status label with count of selected questions"""
        selected_count = sum(1 for var in self.question_vars.values() if var.get())
        self.status_label.config(text=f"Selected: {selected_count} / {len(self.questions)}")
    
    def select_all(self):
        """Select all questions"""
        for var in self.question_vars.values():
            var.set(True)
    
    def deselect_all(self):
        """Deselect all questions"""
        for var in self.question_vars.values():
            var.set(False)
    
    def ok(self):
        """Confirm selection"""
        self.result = {
            qid for qid, var in self.question_vars.items() if var.get()
        }
        self.dialog.unbind("<MouseWheel>")
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel dialog"""
        self.result = None
        self.dialog.unbind("<MouseWheel>")
        self.dialog.destroy()
    
    def show(self) -> Set[str]:
        """Show dialog and return selected question IDs (or None if canceled)"""
        self.dialog.wait_window()
        return self.result
