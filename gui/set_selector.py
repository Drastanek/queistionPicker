"""
Dialog for question set selection
"""
import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path
from typing import Optional, Dict, List


class QuestionSetManager:
    """Question set management"""
    
    def __init__(self, sets_file: Path):
        self.sets_file = sets_file
        self.sets: List[Dict] = []
        self.last_selected: Optional[str] = None
        self.load_sets()
    
    def load_sets(self) -> None:
        """Load available question sets"""
        try:
            if self.sets_file.exists():
                with open(self.sets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.sets = data.get('sets', [])
                    self.last_selected = data.get('last_selected')
            else:
                self.sets = [
                    {
                        "id": "statnice",
                        "name": "State Exams",
                        "description": "Questions for final state exams",
                        "questions_file": "questions_data.json",
                        "state_file": "state.json"
                    }
                ]
                self.save_sets()
        except Exception as e:
            messagebox.showerror("Error", f"Error loading sets: {e}")
            self.sets = []
    
    def save_sets(self) -> None:
        """Save set configurations"""
        try:
            data = {
                'sets': self.sets,
                'last_selected': self.last_selected
            }
            with open(self.sets_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Error saving sets: {e}")
    
    def get_set_by_id(self, set_id: str) -> Optional[Dict]:
        """Get set by ID"""
        for s in self.sets:
            if s['id'] == set_id:
                return s
        return None
    
    def update_last_selected(self, set_id: str) -> None:
        """Update last selected set"""
        self.last_selected = set_id
        self.save_sets()


class SetSelectorDialog:
    """Dialog for question set selection"""
    
    def __init__(self, parent, set_manager: QuestionSetManager):
        self.set_manager = set_manager
        self.selected_set_id: Optional[str] = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Question Set Selection")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
        self.create_widgets()
        
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame,
            text="Select Question Set",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.sets_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 11),
            selectmode=tk.SINGLE,
            height=10
        )
        self.sets_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.sets_listbox.yview)
        
        for s in self.set_manager.sets:
            display_text = f"{s['name']} - {s['description']}"
            self.sets_listbox.insert(tk.END, display_text)
        
        if self.set_manager.last_selected:
            for idx, s in enumerate(self.set_manager.sets):
                if s['id'] == self.set_manager.last_selected:
                    self.sets_listbox.selection_set(idx)
                    self.sets_listbox.see(idx)
                    break
        else:
            if self.set_manager.sets:
                self.sets_listbox.selection_set(0)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(
            button_frame,
            text="Confirm",
            command=self.on_confirm,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Cancel",
            command=self.on_cancel,
            width=15
        ).pack(side=tk.LEFT)
        
        self.sets_listbox.bind('<Double-Button-1>', lambda e: self.on_confirm())
        self.dialog.bind('<Return>', lambda e: self.on_confirm())
        self.dialog.bind('<Escape>', lambda e: self.on_cancel())
    
    def on_confirm(self):
        """Confirm selection"""
        selection = self.sets_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a question set")
            return
        
        idx = selection[0]
        selected_set = self.set_manager.sets[idx]
        self.selected_set_id = selected_set['id']
        
        self.set_manager.update_last_selected(self.selected_set_id)
        
        self.dialog.destroy()
    
    def on_cancel(self):
        """Cancel dialog"""
        self.selected_set_id = None
        self.dialog.destroy()
    
    def show(self) -> Optional[str]:
        """Show dialog and return selected set"""
        self.dialog.wait_window()
        return self.selected_set_id
