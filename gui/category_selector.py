"""
Dialog for category and question selection
"""
import tkinter as tk
from tkinter import ttk
from gui.question_selector import QuestionSelectorDialog


class CategorySelectorDialog:
    """Dialog for selecting categories and specific questions"""
    
    def __init__(self, parent, all_questions, selected_categories, selected_question_ids, dark_mode=False):
        """
        Initialize dialog
        
        Args:
            parent: Parent window
            all_questions: List of all questions
            selected_categories: Set of selected categories
            selected_question_ids: Dict[category -> Set[question_ids]]
            dark_mode: Whether to use dark mode
        """
        self.parent = parent
        self.all_questions = all_questions
        self.selected_categories = set(selected_categories)
        self.selected_question_ids = dict(selected_question_ids)
        self.dark_mode = dark_mode
        
        self.result_categories = None
        self.result_question_ids = None
        if self.dark_mode:
            self.colors = {
                'bg': '#1e1e1e',
                'fg': '#e0e0e0',
                'hover': '#2d2d2d',
                'selected': '#3a3a3a',
                'border': '#444',
                'accent': '#4db8ff'
            }
        else:
            self.colors = {
                'bg': '#ffffff',
                'fg': '#000000',
                'hover': '#f0f0f0',
                'selected': '#e0e0e0',
                'border': '#ccc',
                'accent': '#0078d4'
            }
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Question Selection")
        self.dialog.geometry("700x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.configure(bg=self.colors['bg'])
        
        self.center_window()
        self.setup_style()
        self.create_widgets()
        
    def center_window(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_style(self):
        """Set up ttk style for dialog"""
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('CategorySelector.TFrame', background=self.colors['bg'])
        style.configure('CategorySelector.TLabel', background=self.colors['bg'], foreground=self.colors['fg'])
        style.configure('CategorySelector.TButton', background=self.colors['hover'], foreground=self.colors['fg'])
        style.configure('CategorySelector.TCheckbutton', background=self.colors['bg'], foreground=self.colors['fg'])
    
    def create_widgets(self):
        """Create GUI components of dialog"""
        main_frame = ttk.Frame(self.dialog, padding="15", style='CategorySelector.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame, 
            text="Select Categories and Questions",
            font=('Arial', 14, 'bold'),
            style='CategorySelector.TLabel'
        )
        title_label.pack(pady=(0, 15))
        
        # Instrukce
        instruction_label = ttk.Label(
            main_frame,
            text="Check categories from which you want to select questions and adjust specific question selection:",
            font=('Arial', 10),
            style='CategorySelector.TLabel'
        )
        instruction_label.pack(pady=(0, 10))
        
        canvas_frame = ttk.Frame(main_frame, style='CategorySelector.TFrame')
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        canvas = tk.Canvas(canvas_frame, highlightthickness=0, bg=self.colors['bg'])
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='CategorySelector.TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.dialog.bind("<MouseWheel>", _on_mousewheel)
        
        self.create_categories(scrollable_frame)
        
        button_frame = ttk.Frame(main_frame, style='CategorySelector.TFrame')
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        select_all_button = ttk.Button(
            button_frame,
            text="Select All Categories",
            command=self.select_all_categories,
            style='CategorySelector.TButton'
        )
        select_all_button.pack(side=tk.LEFT, padx=(0, 5))
        
        deselect_all_button = ttk.Button(
            button_frame,
            text="Deselect All Categories",
            command=self.deselect_all_categories,
            style='CategorySelector.TButton'
        )
        deselect_all_button.pack(side=tk.LEFT)
        
        ok_button = ttk.Button(
            button_frame,
            text="OK",
            command=self.ok,
            width=15,
            style='CategorySelector.TButton'
        )
        ok_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_button = ttk.Button(
            button_frame,
            text="Cancel",
            command=self.cancel,
            width=15,
            style='CategorySelector.TButton'
        )
        cancel_button.pack(side=tk.RIGHT)
        
        self.dialog.bind('<Escape>', lambda e: self.cancel())
    
    def create_categories(self, parent):
        """Create list of categories with checkboxes and buttons"""
        categories = sorted(set(q.category for q in self.all_questions))
        
        self.category_vars = {}
        self.question_selector_buttons = {}
        
        for i, category in enumerate(categories):
            cat_frame = ttk.Frame(parent, style='CategorySelector.TFrame')
            cat_frame.pack(fill=tk.X, pady=5, padx=10)
            is_selected = category in self.selected_categories
            var = tk.BooleanVar(value=is_selected)
            self.category_vars[category] = var
            
            checkbox = ttk.Checkbutton(
                cat_frame, 
                text=category,
                variable=var,
                style='CategorySelector.TCheckbutton'
            )
            checkbox.pack(side=tk.LEFT, padx=(0, 10))
            
            cat_questions = [q for q in self.all_questions if q.category == category]
            question_count = len(cat_questions)
            if category not in self.selected_question_ids:
                self.selected_question_ids[category] = {q.id for q in cat_questions}
            
            selected_count = len(self.selected_question_ids[category])
            if selected_count == question_count:
                btn_text = f"Select Questions ({question_count})"
            else:
                btn_text = f"Select Questions ({selected_count}/{question_count})"
            
            selector_btn = ttk.Button(
                cat_frame,
                text=btn_text,
                command=lambda c=category: self.open_question_selector(c),
                style='CategorySelector.TButton'
            )
            selector_btn.pack(side=tk.LEFT)
            self.question_selector_buttons[category] = selector_btn
    
    def open_question_selector(self, category: str):
        """Open dialog for selecting specific questions"""
        cat_questions = [q for q in self.all_questions if q.category == category]
        
        if not cat_questions:
            return
        
        preselected = self.selected_question_ids.get(category, set())
        
        dialog = QuestionSelectorDialog(self.dialog, category, cat_questions, preselected)
        result = dialog.show()
        
        if result is not None:
            self.selected_question_ids[category] = result
            
            selected_count = len(result)
            total_count = len(cat_questions)
            if selected_count == total_count:
                btn_text = f"Select Questions ({total_count})"
            else:
                btn_text = f"Select Questions ({selected_count}/{total_count})"
            self.question_selector_buttons[category].config(text=btn_text)
    
    def select_all_categories(self):
        """Select all categories"""
        for var in self.category_vars.values():
            var.set(True)
    
    def deselect_all_categories(self):
        """Deselect all categories"""
        for var in self.category_vars.values():
            var.set(False)
    
    def ok(self):
        """Confirm selection"""
        self.result_categories = set()
        for category, var in self.category_vars.items():
            if var.get():
                self.result_categories.add(category)
        
        self.result_question_ids = self.selected_question_ids
        self.dialog.unbind("<MouseWheel>")
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel dialog"""
        self.result_categories = None
        self.result_question_ids = None
        self.dialog.unbind("<MouseWheel>")
        self.dialog.destroy()
    
    def show(self):
        """Show dialog and return result"""
        self.dialog.wait_window()
        return self.result_categories, self.result_question_ids
