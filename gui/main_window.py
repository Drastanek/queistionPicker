"""
Main GUI window for Question Picker application
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import time
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from core import QuestionPicker
from gui.rating_table import RatingTableDialog, get_rating_description
from gui.graphs import GraphManager
from gui.question_selector import QuestionSelectorDialog, sort_question_key
from gui.category_selector import CategorySelectorDialog


class QuestionPickerGUI:
    """Main GUI application"""
    
    def __init__(self, root, questions_filename: str = "questions_data.json", 
                 state_filename: str = "state.json", set_name: str = "State Exams",
                 app_manager=None):
        self.root = root
        self.set_name = set_name
        self.app_manager = app_manager
        self.questions_filename = questions_filename
        self.state_filename = state_filename
        self.root.title(f"Question Selection - {set_name}")
        self.root.geometry("1200x900")
        
        self.picker = QuestionPicker(
            questions_filename=questions_filename,
            state_filename=state_filename
        )
        self.selected_categories = self.picker.selected_categories
        self.selected_question_ids = self.picker.selected_question_ids
        self.graph_manager = GraphManager()
        
        self.sort_mode = tk.StringVar(value="category")
        
        self.timer_running = False
        self.timer_paused = False
        self.start_time = None
        self.pause_time = None
        self.elapsed_time = 0
        self.saved_time = 0
        self.timer_id = None
        
        self.dark_mode = False
        self.setup_themes()
        
        self.create_widgets()
        self.refresh_questions_list()
    
    def setup_themes(self):
        """Set up color schemes for light and dark mode"""
        self.themes = {
            'light': {
                'bg': '#ffffff',
                'fg': '#000000',
                'button_bg': '#f0f0f0',
                'entry_bg': '#ffffff',
                'text_bg': '#ffffff',
                'highlight': '#e0e0e0',
                'accent': '#0078d4'
            },
            'dark': {
                'bg': '#1e1e1e',
                'fg': '#e0e0e0',
                'button_bg': '#2d2d2d',
                'entry_bg': '#2d2d2d',
                'text_bg': '#252525',
                'highlight': '#3a3a3a',
                'accent': '#4db8ff'
            }
        }
    
    def get_current_theme(self):
        """Get current theme"""
        return self.themes['dark'] if self.dark_mode else self.themes['light']
    
    def set_graph_colors(self, fig, ax):
        """Set graph colors according to current theme"""
        theme = self.get_current_theme()
        bg_color = theme['bg']
        fg_color = theme['fg']
        
        fig.patch.set_facecolor(bg_color)
        ax.set_facecolor(bg_color)
        ax.spines['bottom'].set_color(fg_color)
        ax.spines['top'].set_color(fg_color)
        ax.spines['left'].set_color(fg_color)
        ax.spines['right'].set_color(fg_color)
        ax.tick_params(colors=fg_color)
    
    def toggle_dark_mode(self):
        """Toggle between light and dark mode"""
        self.dark_mode = not self.dark_mode
        self.apply_theme()
    
    def apply_theme(self):
        """Apply current theme to all components"""
        theme = self.get_current_theme()
        
        self.root.configure(bg=theme['bg'])
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background=theme['bg'])
        style.configure('TLabel', background=theme['bg'], foreground=theme['fg'])
        style.configure('TButton', background=theme['button_bg'], foreground=theme['fg'],
                       bordercolor=theme['highlight'], lightcolor=theme['highlight'], 
                       darkcolor=theme['button_bg'])
        style.map('TButton', 
                 background=[('active', theme['highlight']), ('pressed', theme['highlight'])],
                 foreground=[('active', theme['fg'])])
        style.configure('TCheckbutton', background=theme['bg'], foreground=theme['fg'])
        style.configure('TNotebook', background=theme['bg'])
        style.configure('TNotebook.Tab', background=theme['button_bg'], foreground=theme['fg'])
        style.map('TNotebook.Tab', 
                 background=[('selected', theme['highlight']), ('active', theme['highlight'])])
        style.configure('TLabelframe', background=theme['bg'], foreground=theme['fg'])
        style.configure('TLabelframe.Label', background=theme['bg'], foreground=theme['fg'])
        style.configure('TEntry', fieldbackground=theme['entry_bg'], foreground=theme['fg'],
                       bordercolor=theme['highlight'], lightcolor=theme['highlight'],
                       darkcolor=theme['entry_bg'])
        style.configure('TCombobox', fieldbackground=theme['entry_bg'], foreground=theme['fg'],
                       background=theme['button_bg'], bordercolor=theme['highlight'],
                       arrowcolor=theme['fg'], selectbackground=theme['accent'],
                       selectforeground=theme['fg'])
        style.map('TCombobox',
                 fieldbackground=[('readonly', theme['entry_bg'])],
                 selectbackground=[('readonly', theme['entry_bg'])],
                 selectforeground=[('readonly', theme['fg'])])
        
        self.root.option_add('*TCombobox*Listbox.background', theme['entry_bg'])
        self.root.option_add('*TCombobox*Listbox.foreground', theme['fg'])
        self.root.option_add('*TCombobox*Listbox.selectBackground', theme['accent'])
        self.root.option_add('*TCombobox*Listbox.selectForeground', theme['fg'])
        
        if hasattr(self, 'question_text'):
            self.question_text.configure(
                bg=theme['text_bg'],
                fg=theme['fg'],
                insertbackground=theme['fg']
            )
        
        if hasattr(self, 'note_text'):
            self.note_text.configure(
                bg=theme['text_bg'],
                fg=theme['fg'],
                insertbackground=theme['fg']
            )
        
        if hasattr(self, 'history_text'):
            self.history_text.configure(
                bg=theme['text_bg'],
                fg=theme['fg'],
                insertbackground=theme['fg']
            )
        
        if hasattr(self, 'new_description_text'):
            self.new_description_text.configure(
                bg=theme['text_bg'],
                fg=theme['fg'],
                insertbackground=theme['fg']
            )
        
        if hasattr(self, 'detail_text'):
            self.detail_text.configure(
                bg=theme['text_bg'],
                fg=theme['fg'],
                insertbackground=theme['fg']
            )
        
        if hasattr(self, 'questions_listbox'):
            self.questions_listbox.configure(
                bg=theme['text_bg'],
                fg=theme['fg'],
                selectbackground=theme['accent'],
                selectforeground=theme['fg']
            )
        
        if hasattr(self, 'picker_rating_canvas'):
            self.picker_rating_canvas.get_tk_widget().configure(bg=theme['bg'])
        if hasattr(self, 'picker_time_canvas'):
            self.picker_time_canvas.get_tk_widget().configure(bg=theme['bg'])
        if hasattr(self, 'canvas'):
            self.canvas.get_tk_widget().configure(bg=theme['bg'])
        if hasattr(self, 'time_canvas'):
            self.time_canvas.get_tk_widget().configure(bg=theme['bg'])
        
        if hasattr(self.picker, 'current_question') and self.picker.current_question:
            if hasattr(self, 'picker_rating_canvas'):
                self.update_picker_graphs(self.picker.current_question.id)
        
        if hasattr(self, 'canvas') and hasattr(self, 'questions_listbox'):
            if hasattr(self, 'fig') and hasattr(self, 'ax'):
                self.set_graph_colors(self.fig, self.ax)
            if hasattr(self, 'time_fig') and hasattr(self, 'time_ax'):
                self.set_graph_colors(self.time_fig, self.time_ax)
            
            selected = self.questions_listbox.curselection()
            if selected:
                question_id = self.questions_listbox.get(selected[0]).split('.')[0]
                self.plot_rating_history(question_id)
                self.plot_time_history(question_id)
            else:
                self.canvas.draw()
                self.time_canvas.draw()
        
        if hasattr(self, 'dark_mode_button'):
            mode_text = '☀️ Light Mode' if self.dark_mode else '🌙 Dark Mode'
            self.dark_mode_button.configure(text=mode_text)
    
    def create_widgets(self):
        """Create GUI components"""
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        self.picker_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.picker_frame, text="Question Picker")
        
        self.management_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.management_frame, text="Question Management")
        
        self.create_picker_tab()
        self.create_management_tab()
        
        self.dark_mode_button = ttk.Button(self.root, text="🌙 Dark Mode", 
                                          command=self.toggle_dark_mode, width=15)
        self.dark_mode_button.place(relx=1.0, rely=0.0, anchor='ne', x=-10, y=10)
        
        self.apply_theme()
    
    def create_picker_tab(self):
        """Create question picker tab"""
        canvas = tk.Canvas(self.picker_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.picker_frame, orient="vertical", command=canvas.yview)
        self.scrollable_picker_frame = ttk.Frame(canvas)
        
        self.scrollable_picker_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas_window = canvas.create_window((0, 0), window=self.scrollable_picker_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        main_frame = self.scrollable_picker_frame
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        self.select_questions_button = ttk.Button(
            main_frame, 
            text="⚙️ Select Categories and Questions", 
            command=self.open_category_selector,
            width=25
        )
        self.select_questions_button.grid(row=0, column=0, sticky=tk.W, pady=(0, 10), padx=10)
        
        self.selection_info_label = ttk.Label(
            main_frame,
            text=self.get_selection_info_text(),
            font=('Arial', 9, 'italic'),
            foreground='#666'
        )
        self.selection_info_label.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(0, 10), padx=10)
        
        pick_button = ttk.Button(main_frame, text="🎲 Pick Random Question", 
                                command=self.pick_question,
                                width=25)
        pick_button.grid(row=2, column=0, columnspan=2, pady=10)
        
        separator1 = ttk.Separator(main_frame, orient='horizontal')
        separator1.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10, padx=10)
        
        question_label = ttk.Label(main_frame, text="Current Question:", 
                                   font=('Arial', 12, 'bold'))
        question_label.grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(0, 5), padx=10)
        
        question_display_frame = ttk.LabelFrame(main_frame, text="", padding="10")
        question_display_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10), padx=10)
        question_display_frame.columnconfigure(0, weight=1)
        
        self.category_display = ttk.Label(question_display_frame, text="", 
                                         font=('Arial', 10, 'bold'))
        self.category_display.grid(row=0, column=0, sticky=tk.W)
        
        self.number_display = ttk.Label(question_display_frame, text="", 
                                       font=('Arial', 10))
        self.number_display.grid(row=1, column=0, sticky=tk.W)
        
        self.description_display = ttk.Label(question_display_frame, text="", 
                                            font=('Arial', 11), wraplength=950, anchor='w', justify='left')
        self.description_display.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        self.create_rating_section(main_frame, row_start=6, column=0)
        self.create_timer_section(main_frame, row_start=6, column=1)
        self.create_note_and_save_section(main_frame, row_start=7)
        self.create_history_section(main_frame, row_start=11)
        self.create_picker_graphs(main_frame, row_start=14)
        
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.picker_frame.bind("<MouseWheel>", _on_mousewheel)
    
    def get_selection_info_text(self):
        """Get text with information about selected categories"""
        if not self.selected_categories:
            return "No categories selected"
        
        categories_list = sorted(self.selected_categories)
        if len(categories_list) <= 3:
            return f"Selected categories: {', '.join(categories_list)}"
        else:
            return f"{len(categories_list)} categories selected: {', '.join(categories_list[:3])}, ..."
    
    def open_category_selector(self):
        """Open dialog for selecting categories and questions"""
        dialog = CategorySelectorDialog(
            self.root,
            self.picker.questions,
            self.selected_categories,
            self.selected_question_ids,
            dark_mode=self.dark_mode
        )
        result_categories, result_question_ids = dialog.show()
        
        if result_categories is not None:
            self.selected_categories = result_categories
            self.selected_question_ids = result_question_ids
            
            self.picker.selected_categories = self.selected_categories
            self.picker.selected_question_ids = self.selected_question_ids
            self.picker.save_state()
            
            self.selection_info_label.config(text=self.get_selection_info_text())
    
    def create_timer_section(self, parent, row_start, column):
        """Create timer section"""
        timer_frame = ttk.LabelFrame(parent, text="Timer", padding="10")
        timer_frame.grid(row=row_start, column=column, sticky=(tk.W, tk.E, tk.N), pady=(10, 10), padx=10)
        
        timer_display_frame = ttk.Frame(timer_frame)
        timer_display_frame.pack(pady=10)
        
        self.timer_label = ttk.Label(timer_display_frame, text="00:00", 
                                     font=('Arial', 32, 'bold'), foreground='#2E86AB')
        self.timer_label.pack(pady=10)
        
        self.pause_button = ttk.Button(timer_display_frame, text="⏸ Pause", 
                                      command=self.toggle_pause, width=15)
        self.pause_button.pack(pady=5)
    
    def create_note_and_save_section(self, parent, row_start):
        """Create note and save button section"""
        note_label = ttk.Label(parent, text="Note (optional):", 
                              font=('Arial', 10, 'bold'))
        note_label.grid(row=row_start, column=0, columnspan=2, sticky=tk.W, pady=(10, 5), padx=10)
        
        note_sublabel = ttk.Label(parent, 
                                 text="What was missing? What was difficult? (e.g., 'missing formula', 'incomplete definition')",
                                 font=('Arial', 8, 'italic'),
                                 foreground='#666')
        note_sublabel.grid(row=row_start+1, column=0, columnspan=2, sticky=tk.W, pady=(0, 5), padx=10)
        
        self.note_text = tk.Text(parent, height=3, wrap=tk.WORD,
                                font=('Arial', 9))
        self.note_text.grid(row=row_start+2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10), padx=10)
        
        save_rating_button = ttk.Button(parent, text="💾 Save Rating", 
                                       command=self.save_rating)
        save_rating_button.grid(row=row_start+3, column=0, columnspan=2, pady=5)
    
    def create_rating_section(self, parent, row_start, column):
        """Create rating section"""
        rating_main_frame = ttk.LabelFrame(parent, text="Knowledge Rating", padding="10")
        rating_main_frame.grid(row=row_start, column=column, sticky=(tk.W, tk.E, tk.N), pady=(10, 10), padx=10)
        
        self.rating_var = tk.DoubleVar(value=0)
        self.rating_selected = False
        
        self.open_rating_button = ttk.Button(rating_main_frame, text="📊 Rate Using Table", 
                                            command=self.open_rating_table,
                                            width=25)
        self.open_rating_button.pack(pady=(0, 10))
        
        self.rating_display_label = ttk.Label(rating_main_frame, text="Rating: 0/10", 
                                             font=('Arial', 11, 'bold'),
                                             foreground='#2E86AB')
        self.rating_display_label.pack(pady=5)
        
        self.rating_desc_label = ttk.Label(rating_main_frame, text="Tabula rasa", 
                                          font=('Arial', 9, 'italic'),
                                          foreground='#666')
        self.rating_desc_label.pack(pady=(0, 10))
    
    def create_history_section(self, parent, row_start):
        """Create history section"""
        separator2 = ttk.Separator(parent, orient='horizontal')
        separator2.grid(row=row_start, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10, padx=10)
        
        history_label = ttk.Label(parent, text="Rating History:", 
                                 font=('Arial', 11, 'bold'))
        history_label.grid(row=row_start+1, column=0, columnspan=2, sticky=tk.W, pady=(0, 5), padx=10)
        
        self.history_text = scrolledtext.ScrolledText(parent, height=6, wrap=tk.WORD)
        self.history_text.grid(row=row_start+2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10), padx=10)
        self.history_text.config(state=tk.DISABLED)
    
    def create_picker_graphs(self, parent, row_start):
        """Create graphs in picker tab"""
        separator3 = ttk.Separator(parent, orient='horizontal')
        separator3.grid(row=row_start, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10, padx=10)
        
        graphs_frame = ttk.Frame(parent)
        graphs_frame.grid(row=row_start+1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10), padx=10)
        graphs_frame.columnconfigure(0, weight=1)
        graphs_frame.columnconfigure(1, weight=1)
        
        rating_graph_frame = ttk.LabelFrame(graphs_frame, text="Rating Progress", padding="5")
        rating_graph_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        self.picker_rating_fig = Figure(figsize=(4, 2.5), dpi=80)
        self.picker_rating_ax = self.picker_rating_fig.add_subplot(111)
        self.set_graph_colors(self.picker_rating_fig, self.picker_rating_ax)
        self.picker_rating_canvas = FigureCanvasTkAgg(self.picker_rating_fig, master=rating_graph_frame)
        self.picker_rating_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        time_graph_frame = ttk.LabelFrame(graphs_frame, text="Response Time Progress", padding="5")
        time_graph_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        self.picker_time_fig = Figure(figsize=(4, 2.5), dpi=80)
        self.picker_time_ax = self.picker_time_fig.add_subplot(111)
        self.set_graph_colors(self.picker_time_fig, self.picker_time_ax)
        self.picker_time_canvas = FigureCanvasTkAgg(self.picker_time_fig, master=time_graph_frame)
        self.picker_time_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_management_tab(self):
        """Create question management tab"""
        frame = self.management_frame
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=3)
        
        left_frame = ttk.LabelFrame(frame, text="Question List", padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        left_frame.rowconfigure(0, weight=1)
        left_frame.columnconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL)
        self.questions_listbox = tk.Listbox(left_frame, yscrollcommand=scrollbar.set, 
                                           height=25, width=30)
        scrollbar.config(command=self.questions_listbox.yview)
        
        self.questions_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        self.questions_listbox.bind('<<ListboxSelect>>', self.on_question_select)
        
        sort_frame = ttk.Frame(left_frame)
        sort_frame.grid(row=1, column=0, columnspan=2, pady=(10, 0), sticky=(tk.W, tk.E))
        
        ttk.Label(sort_frame, text="Sort by:").pack(side=tk.LEFT, padx=(0, 5))
        sort_combo = ttk.Combobox(sort_frame, textvariable=self.sort_mode, 
                                 values=["category", "rating_asc", "rating_desc"],
                                 state="readonly", width=15)
        sort_combo.pack(side=tk.LEFT)
        sort_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_questions_list())
        
        def update_combo_display(*args):
            mode = self.sort_mode.get()
            display_map = {
                "category": "Category",
                "rating_asc": "Worst First",
                "rating_desc": "Best First"
            }
            sort_combo['values'] = list(display_map.values())
            if mode in display_map:
                index = list(display_map.keys()).index(mode)
                sort_combo.current(index)
        
        def on_sort_change(event):
            index = sort_combo.current()
            modes = ["category", "rating_asc", "rating_desc"]
            if 0 <= index < len(modes):
                self.sort_mode.set(modes[index])
                self.refresh_questions_list()
        
        sort_combo.bind('<<ComboboxSelected>>', on_sort_change)
        update_combo_display()
        
        button_frame = ttk.Frame(left_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="Remove Selected", 
                  command=self.remove_selected_question).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Refresh List", 
                  command=self.refresh_questions_list).pack(side=tk.LEFT, padx=5)
        
        if self.app_manager:
            ttk.Separator(left_frame, orient='horizontal').grid(row=3, column=0, columnspan=2, 
                                                                sticky=(tk.W, tk.E), pady=10)
            change_set_frame = ttk.Frame(left_frame)
            change_set_frame.grid(row=4, column=0, columnspan=2, pady=(5, 0))
            ttk.Label(change_set_frame, text=f"Current Set: {self.set_name}", 
                     font=('Arial', 9, 'bold')).pack(pady=(0, 5))
            ttk.Button(change_set_frame, text="🔄 Change Question Set", 
                      command=self.change_question_set, width=25).pack()
        
        self.create_right_management_panel(frame)
        
        frame.rowconfigure(0, weight=1)
    
    def create_right_management_panel(self, parent):
        """Create right panel of management tab"""
        right_frame = ttk.Frame(parent)
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(1, weight=1)
        
        add_frame = ttk.LabelFrame(right_frame, text="Add New Question", padding="10")
        add_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        add_frame.columnconfigure(1, weight=1)
        
        ttk.Label(add_frame, text="Category:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.new_category_var = tk.StringVar()
        category_combo = ttk.Combobox(add_frame, textvariable=self.new_category_var, 
                                     values=["TZI", "IKT", "Profilace"])
        category_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        ttk.Label(add_frame, text="Number:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.new_number_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.new_number_var).grid(row=1, column=1, 
                                                                    sticky=(tk.W, tk.E), 
                                                                    pady=5, padx=(5, 0))
        
        ttk.Label(add_frame, text="Description:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.new_description_text = tk.Text(add_frame, height=3, width=40, wrap=tk.WORD)
        self.new_description_text.grid(row=2, column=1, sticky=(tk.W, tk.E), 
                                      pady=5, padx=(5, 0))
        
        ttk.Button(add_frame, text="Add Question", 
                  command=self.add_new_question).grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Separator(right_frame, orient='horizontal').grid(row=1, column=0, columnspan=2, 
                                                            sticky=(tk.W, tk.E), pady=10)
        
        detail_frame = ttk.LabelFrame(right_frame, text="Question Detail", padding="10")
        detail_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        detail_frame.columnconfigure(0, weight=1)
        
        self.detail_text = scrolledtext.ScrolledText(detail_frame, height=10, 
                                                     width=50, wrap=tk.WORD)
        self.detail_text.pack(fill=tk.BOTH, expand=True)
        self.detail_text.config(state=tk.DISABLED)
        
        self.create_management_graphs(right_frame)
    
    def create_management_graphs(self, parent):
        """Create graphs in management tab"""
        graph_frame = ttk.LabelFrame(parent, text="Rating History Graph", padding="10")
        graph_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), 
                        pady=(10, 0))
        graph_frame.columnconfigure(0, weight=1)
        graph_frame.rowconfigure(0, weight=1)
        
        self.fig = Figure(figsize=(6, 2.5), dpi=80)
        self.ax = self.fig.add_subplot(111)
        self.set_graph_colors(self.fig, self.ax)
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        time_graph_frame = ttk.LabelFrame(parent, text="Response Time Graph", padding="10")
        time_graph_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), 
                             pady=(10, 0))
        time_graph_frame.columnconfigure(0, weight=1)
        time_graph_frame.rowconfigure(0, weight=1)
        
        self.time_fig = Figure(figsize=(6, 2.5), dpi=80)
        self.time_ax = self.time_fig.add_subplot(111)
        self.set_graph_colors(self.time_fig, self.time_ax)
        self.time_canvas = FigureCanvasTkAgg(self.time_fig, master=time_graph_frame)
        self.time_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def toggle_pause(self):
        """Toggle between Pause/Continue"""
        if self.timer_paused:
            # Continue from pause
            self.continue_timer()
        else:
            # Pause the timer
            self.pause_timer()
    
    def start_timer(self):
        """Start the timer"""
        self.timer_running = True
        self.timer_paused = False
        self.start_time = time.time() - self.elapsed_time
        self.pause_button.config(text="⏸ Pause")
        self.update_timer()
    
    def pause_timer(self):
        """Pause the timer"""
        self.timer_paused = True
        self.pause_time = time.time()
        self.pause_button.config(text="▶ Continue")
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
    
    def continue_timer(self):
        """Continue the timer from pause"""
        self.timer_paused = False
        pause_duration = time.time() - self.pause_time
        self.start_time += pause_duration
        self.pause_button.config(text="⏸ Pause")
        self.update_timer()
    
    def stop_timer(self):
        """Stop the timer and save elapsed time"""
        if self.timer_running:
            # Save the elapsed time before stopping
            self.saved_time = self.elapsed_time
            self.timer_running = False
            self.timer_paused = False
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None
    
    def reset_timer(self):
        """Reset the timer"""
        self.stop_timer()
        self.elapsed_time = 0
        self.saved_time = 0
        self.timer_label.config(text="00:00")
        self.pause_button.config(text="⏸ Pause")
    
    def update_timer(self):
        """Update timer display"""
        if self.timer_running and not self.timer_paused:
            self.elapsed_time = time.time() - self.start_time
            minutes = int(self.elapsed_time // 60)
            seconds = int(self.elapsed_time % 60)
            self.timer_label.config(text=f"{minutes:02d}:{seconds:02d}")
            self.timer_id = self.root.after(100, self.update_timer)
    
    def pick_question(self):
        """Pick a random question"""
        if not self.selected_categories:
            messagebox.showwarning("Warning", "Select at least one category!")
            return
        
        selected_ids = set()
        for category in self.selected_categories:
            if category in self.selected_question_ids:
                selected_ids.update(self.selected_question_ids[category])
        
        question = self.picker.pick_random_question_by_ids(self.selected_categories, selected_ids)
        
        if question is None:
            messagebox.showinfo("Info", "No questions available")
            return
        
        self.reset_timer()
        self.start_timer()
        
        self.picker.current_question = question
        self.display_question(question)
        self.display_history(question.id)
        
        self.note_text.delete(1.0, tk.END)
        
        self.rating_var.set(0)
        self.rating_selected = False
        self.update_rating_display()
        
        self.update_picker_graphs(question.id)
    
    def display_question(self, question):
        """Display question"""
        self.category_display.config(text=f"Category: {question.category}")
        self.number_display.config(text=f"Number: {question.number}")
        self.description_display.config(text=question.description)
    
    def display_history(self, question_id):
        """Display rating history"""
        state = self.picker.get_question_state(question_id)
        ratings = state.ratings
        
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        
        if not ratings:
            self.history_text.insert(tk.END, "This question has not been rated yet.\n")
        else:
            self.history_text.insert(tk.END, f"Number of ratings: {len(ratings)}\n")
            self.history_text.insert(tk.END, f"Last rating: {state.last_rating}/10\n\n")
            self.history_text.insert(tk.END, "History:\n")
            
            for i, rating_entry in enumerate(reversed(ratings[-10:]), 1):
                timestamp = rating_entry.timestamp
                rating = rating_entry.rating
                time_seconds = rating_entry.time_seconds
                note = rating_entry.note
                
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%d.%m.%Y %H:%M:%S")
                
                if time_seconds is not None:
                    minutes = int(time_seconds // 60)
                    seconds = int(time_seconds % 60)
                    time_info = f" ({minutes}:{seconds:02d})"
                else:
                    time_info = ""
                
                self.history_text.insert(tk.END, f"{i}. {time_str} - {rating}/10{time_info}\n")
                if note:
                    self.history_text.insert(tk.END, f"   📝 {note}\n")
        
        self.history_text.config(state=tk.DISABLED)
    
    def open_rating_table(self):
        """Open rating table dialog"""
        if self.picker.current_question is None:
            messagebox.showwarning("Warning", "First select a question!")
            return
        
        current_rating = self.rating_var.get()
        dialog = RatingTableDialog(self.root, current_rating, dark_mode=self.dark_mode)
        result = dialog.show()
        
        if result is not None:
            self.rating_var.set(result)
            self.rating_selected = True
            self.update_rating_display()
    
    def update_rating_display(self):
        """Update selected rating display"""
        rating = self.rating_var.get()
        self.rating_display_label.config(text=f"Rating: {rating:.0f}/10")
        
        desc = get_rating_description(rating)
        if desc:
            self.rating_desc_label.config(text=desc['level'])
        else:
            self.rating_desc_label.config(text="")
    
    def save_rating(self):
        """Save rating"""
        if self.picker.current_question is None:
            messagebox.showwarning("Warning", "First select a question!")
            return
        
        if not self.rating_selected:
            messagebox.showwarning("Warning", "First rate the question using the rating table!")
            return
        
        rating = round(self.rating_var.get())
        question_id = self.picker.current_question.id
        
        note = self.note_text.get(1.0, tk.END).strip()
        
        # Get time from saved_time (if stopped) or current elapsed_time (if still running)
        time_seconds = None
        if self.timer_running:
            time_seconds = self.elapsed_time
            self.stop_timer()
        elif self.saved_time > 0:
            time_seconds = self.saved_time
        
        self.picker.add_rating(question_id, rating, time_seconds, note if note else None)
        self.display_history(question_id)
        
        self.note_text.delete(1.0, tk.END)
        
        self.rating_var.set(0)
        self.rating_selected = False
        self.update_rating_display()
        
        self.update_picker_graphs(question_id)
        
        time_msg = ""
        if time_seconds is not None:
            minutes = int(time_seconds // 60)
            seconds = int(time_seconds % 60)
            time_msg = f" Time: {minutes}:{seconds:02d}"
        
        messagebox.showinfo("Done", f"Rating {rating}/10 saved!{time_msg}")
    
    def update_picker_graphs(self, question_id):
        """Update graphs in main tab"""
        state = self.picker.get_question_state(question_id)
        self.graph_manager.plot_rating_history(
            self.picker_rating_ax, self.picker_rating_fig, 
            self.picker_rating_canvas, state, self.dark_mode
        )
        self.graph_manager.plot_time_history(
            self.picker_time_ax, self.picker_time_fig, 
            self.picker_time_canvas, state, self.dark_mode
        )
    
    def plot_rating_history(self, question_id):
        """Plot rating graph in management tab"""
        state = self.picker.get_question_state(question_id)
        self.graph_manager.plot_rating_history(
            self.ax, self.fig, self.canvas, state, self.dark_mode
        )
    
    def plot_time_history(self, question_id):
        """Plot time graph in management tab"""
        state = self.picker.get_question_state(question_id)
        self.graph_manager.plot_time_history(
            self.time_ax, self.time_fig, self.time_canvas, state, self.dark_mode
        )
    
    def get_question_sort_key(self, question):
        """Get sort key for question based on selected mode"""
        mode = self.sort_mode.get()
        
        if mode == "rating_asc":
            state = self.picker.get_question_state(question.id)
            if state.last_rating is None:
                return (-1, question.category, sort_question_key(question))
            return (state.last_rating, question.category, sort_question_key(question))
        
        elif mode == "rating_desc":
            state = self.picker.get_question_state(question.id)
            if state.last_rating is None:
                return (11, question.category, sort_question_key(question))
            return (-state.last_rating, question.category, sort_question_key(question))
        
        else:
            return (question.category, sort_question_key(question))
    
    def refresh_questions_list(self):
        """Refresh question list in listbox"""
        self.questions_listbox.delete(0, tk.END)
        
        sorted_questions = sorted(self.picker.questions, key=self.get_question_sort_key)
        
        for question in sorted_questions:
            state = self.picker.get_question_state(question.id)
            rating_str = f" [{state.last_rating:.1f}]" if state.last_rating is not None else " [?]"
            display_text = f"{question.category} - {question.number}{rating_str}: {question.description[:25]}..."
            self.questions_listbox.insert(tk.END, display_text)
    
    def on_question_select(self, event):
        """When a question is selected from the list"""
        selection = self.questions_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        sorted_questions = sorted(self.picker.questions, key=self.get_question_sort_key)
        
        if index >= len(sorted_questions):
            return
        
        question = sorted_questions[index]
        self.display_question_detail(question)
        self.plot_rating_history(question.id)
        self.plot_time_history(question.id)
    
    def display_question_detail(self, question):
        """Display question detail"""
        state = self.picker.get_question_state(question.id)
        ratings = state.ratings
        last_rating = state.last_rating if state.last_rating is not None else 'N/A'
        
        detail = f"ID: {question.id}\n"
        detail += f"Category: {question.category}\n"
        detail += f"Number: {question.number}\n"
        detail += f"Description: {question.description}\n\n"
        detail += f"Number of ratings: {len(ratings)}\n"
        detail += f"Last rating: {last_rating}/10\n"
        
        times = [r.time_seconds for r in ratings if r.time_seconds is not None]
        if times:
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            detail += f"\nTime statistics:\n"
            detail += f"  Average: {int(avg_time//60)}:{int(avg_time%60):02d}\n"
            detail += f"  Minimum: {int(min_time//60)}:{int(min_time%60):02d}\n"
            detail += f"  Maximum: {int(max_time//60)}:{int(max_time%60):02d}\n"
        
        if ratings:
            detail += "\nRating history:\n"
            for rating_entry in reversed(ratings[-10:]):
                timestamp = rating_entry.timestamp
                rating = rating_entry.rating
                time_seconds = rating_entry.time_seconds
                note = rating_entry.note
                
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%d.%m.%Y %H:%M")
                
                if time_seconds is not None:
                    minutes = int(time_seconds // 60)
                    seconds = int(time_seconds % 60)
                    time_info = f" ({minutes}:{seconds:02d})"
                else:
                    time_info = ""
                
                detail += f"  {time_str}: {rating}/10{time_info}\n"
                if note:
                    detail += f"    📝 {note}\n"
        
        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(1.0, detail)
        self.detail_text.config(state=tk.DISABLED)
    
    def add_new_question(self):
        """Add new question"""
        category = self.new_category_var.get().strip()
        number = self.new_number_var.get().strip()
        description = self.new_description_text.get(1.0, tk.END).strip()
        
        if not category or not number or not description:
            messagebox.showwarning("Warning", "Fill in all fields!")
            return
        
        success, message = self.picker.add_question(category, number, description)
        
        if success:
            messagebox.showinfo("Done", message)
            self.new_category_var.set("")
            self.new_number_var.set("")
            self.new_description_text.delete(1.0, tk.END)
            self.refresh_questions_list()
        else:
            messagebox.showerror("Error", message)
    
    def remove_selected_question(self):
        """Remove selected question"""
        selection = self.questions_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Select a question to remove!")
            return
        
        index = selection[0]
        sorted_questions = sorted(self.picker.questions, key=self.get_question_sort_key)
        question = sorted_questions[index]
        
        confirm = messagebox.askyesno("Confirmation", 
                                     f"Do you really want to remove this question:\n\n"
                                     f"{question.category} - {question.number}\n"
                                     f"{question.description}")
        
        if confirm:
            self.picker.remove_question(question.id)
            self.refresh_questions_list()
            
            self.detail_text.config(state=tk.NORMAL)
            self.detail_text.delete(1.0, tk.END)
            self.detail_text.config(state=tk.DISABLED)
            
            self.ax.clear()
            self.canvas.draw()
            self.time_ax.clear()
            self.time_canvas.draw()
            
            messagebox.showinfo("Done", "Question has been removed")
    
    def change_question_set(self):
        """Change question set"""
        self.picker.save_state()
        
        if self.app_manager:
            selected_set = self.app_manager.show_change_set_dialog()
            if selected_set:
                self.app_manager.restart_with_new_set(selected_set)

