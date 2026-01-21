import tkinter as tk
from tkinter import ttk

class RatingTableDialog:
    """Dialog with rating table for selecting point rating"""
    
    RATING_LEVELS = [
        {
            'points': 0,
            'level': 'Tabula rasa',
            'description': 'Žádná odpověď nebo odpověď obsahuje fatální chyby, které jsou v přímém rozporu se základními definicemi v materiálech.'
        },
        {
            'points': '1-2',
            'level': 'Tušení souvislostí',
            'description': 'Povědomí o existenci pojmu a jeho hrubém zařazení do kontextu (vím, "kam to patří"). Nedokážu však formulovat definici ani vysvětlit princip fungování. Používám neodborný, laický jazyk a vágní vyjadřování.'
        },
        {
            'points': '3-4',
            'level': 'Povrchní znalost',
            'description': 'Schopnost podat hrubou, neúplnou definici. V odpovědi chybí klíčová odborná slova (keywords). Uvedu "co to je", ale nedokážu správně či detailně vysvětlit "jak to funguje". Odpověď postrádá logickou strukturu.'
        },
        {
            'points': '5-6',
            'level': 'Základní přehled',
            'description': 'Hranice úspěšnosti. Odpověď je fakticky správná a obsahuje základní definici i základní rozdělení tématu. Je to memorování bez hlubšího pochopení. Chybí širší souvislosti, uvedení do praxe, srovnání s alternativami nebo uvedení výhod/nevýhod.'
        },
        {
            'points': '7-8',
            'level': 'Solidní znalost',
            'description': 'Používání přesné odborné terminologie. Odpověď je strukturovaná (úvod, stať, závěr/použití). Vysvětluji nejen princip, ale i vnitřní mechanismy a logiku fungování. Dokážu téma zasadit do širšího rámce (např. hierarchie, vrstvy, procesy).'
        },
        {
            'points': 9,
            'level': 'Velmi dobrá znalost',
            'description': 'Odpověď je komplexní a pokrývá téměř 100 % obsahu studijního materiálu. Obsahuje definice, principy, dělení, použití i kritické zhodnocení (výhody/nevýhody). Chybí pouze marginální detaily (např. specifické konstanty, složité vzorce z paměti nebo minoritní výjimky).'
        },
        {
            'points': 10,
            'level': 'Expert (Mastery)',
            'description': 'Dokonalá shoda s materiály. Definice jsou přesné (formální). Odpověď obsahuje "extra" prvky vyžadované materiály: matematický aparát (vzorce, složitost), vizualizaci (schémata, grafy, nákresy z paměti) a kontextuální data (přesná čísla norem, standardů, historické pozadí).'
        }
    ]
    
    def __init__(self, parent, current_rating=5, dark_mode=False):
        """
        Initialize rating table dialog
        
        Args:
            parent: Parent window
            current_rating: Current rating (for preselection)
            dark_mode: Whether to use dark mode
        """
        self.parent = parent
        self.result = None
        self.current_rating = current_rating
        self.dark_mode = dark_mode
        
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
        self.dialog.title("Rating Table")
        self.dialog.geometry("900x700")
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
        
        # dark/light mode
        style.configure('Rating.TFrame', background=self.colors['bg'])
        style.configure('Rating.TLabel', background=self.colors['bg'], foreground=self.colors['fg'])
        style.configure('Rating.TButton', background=self.colors['hover'], foreground=self.colors['fg'])
    
    def create_widgets(self):
        """Create GUI components of dialog"""
        main_frame = ttk.Frame(self.dialog, padding="15", style='Rating.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame, 
            text="Ohodnoť svou znalost otázky",
            font=('Arial', 14, 'bold'),
            style='Rating.TLabel'
        )
        title_label.pack(pady=(0, 15))
        
        instruction_label = ttk.Label(
            main_frame,
            text="Klikni na řádek, který nejlépe odpovídá úrovni tvé odpovědi:",
            font=('Arial', 10),
            style='Rating.TLabel'
        )
        instruction_label.pack(pady=(0, 10))
        
        table_frame = ttk.Frame(main_frame, style='Rating.TFrame')
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        canvas = tk.Canvas(table_frame, highlightthickness=0, 
                          bg=self.colors['bg'])
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='Rating.TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.create_rating_table(scrollable_frame)
        
        button_frame = ttk.Frame(main_frame, style='Rating.TFrame')
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        cancel_button = ttk.Button(
            button_frame,
            text="Zrušit",
            command=self.cancel,
            width=15,
            style='Rating.TButton'
        )
        cancel_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        if self.current_rating is not None:
            current_label = ttk.Label(
                button_frame,
                text=f"Aktuální hodnocení: {self.current_rating}/10",
                font=('Arial', 10, 'italic'),
                foreground=self.colors['accent'],
                style='Rating.TLabel'
            )
            current_label.pack(side=tk.LEFT)
        
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        
    def create_rating_table(self, parent):
        """Create interactive rating table"""
        header_frame = tk.Frame(parent, relief=tk.RAISED, borderwidth=1,
                               bg=self.colors['hover'])
        header_frame.pack(fill=tk.X, pady=(0, 2))
        
        tk.Label(
            header_frame, 
            text="Body", 
            font=('Arial', 10, 'bold'),
            width=8,
            anchor=tk.CENTER,
            bg=self.colors['hover'],
            fg=self.colors['fg']
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        tk.Label(
            header_frame, 
            text="Úroveň znalosti", 
            font=('Arial', 10, 'bold'),
            width=20,
            anchor=tk.W,
            bg=self.colors['hover'],
            fg=self.colors['fg']
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        tk.Label(
            header_frame, 
            text="Obecný popis kvality odpovědi", 
            font=('Arial', 10, 'bold'),
            anchor=tk.W,
            bg=self.colors['hover'],
            fg=self.colors['fg']
        ).pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
        
        # Řádky tabulky
        for level in self.RATING_LEVELS:
            self.create_rating_row(parent, level)
    
    def create_rating_row(self, parent, level):
        """Create one row of the rating table"""
        # Determine color based on points
        points_str = str(level['points'])
        if self.dark_mode:
            # Dark mode colors
            if points_str == '0':
                bg_color = '#3d1f1f'  # Dark red
            elif points_str in ['1-2', '3-4']:
                bg_color = '#3d2e1f'  # Dark orange
            elif points_str in ['5-6']:
                bg_color = '#3d3d1f'  # Dark yellow
            elif points_str in ['7-8']:
                bg_color = '#1f3d1f'  # Dark green
            else:  # 9, 10
                bg_color = '#2d4d2d'  # Green
        else:
            # Light mode colors
            if points_str == '0':
                bg_color = '#ffebee'  # Light red
            elif points_str in ['1-2', '3-4']:
                bg_color = '#fff3e0'  # Light orange
            elif points_str in ['5-6']:
                bg_color = '#fff9c4'  # Light yellow
            elif points_str in ['7-8']:
                bg_color = '#e8f5e9'  # Light green
            else:  # 9, 10
                bg_color = '#c8e6c9'  # Green
        
        # Frame for the row
        row_frame = tk.Frame(
            parent, 
            relief=tk.RAISED, 
            borderwidth=1,
            bg=bg_color,
            cursor='hand2'
        )
        row_frame.pack(fill=tk.X, pady=1)
        
        points_label = tk.Label(
            row_frame,
            text=str(level['points']),
            font=('Arial', 12, 'bold'),
            width=8,
            bg=bg_color,
            fg=self.colors['fg'],
            anchor=tk.CENTER
        )
        points_label.pack(side=tk.LEFT, padx=5, pady=8)
        
        level_label = tk.Label(
            row_frame,
            text=level['level'],
            font=('Arial', 10, 'bold'),
            width=20,
            bg=bg_color,
            fg=self.colors['fg'],
            anchor=tk.W
        )
        level_label.pack(side=tk.LEFT, padx=5, pady=8)
        
        description_label = tk.Label(
            row_frame,
            text=level['description'],
            font=('Arial', 9),
            bg=bg_color,
            fg=self.colors['fg'],
            anchor=tk.W,
            justify=tk.LEFT,
            wraplength=500
        )
        description_label.pack(side=tk.LEFT, padx=5, pady=8, fill=tk.X, expand=True)
        
        # Bind click on the entire row and all labels
        for widget in [row_frame, points_label, level_label, description_label]:
            widget.bind('<Button-1>', lambda e, p=level['points']: self.select_rating(p))
            widget.bind('<Enter>', lambda e, f=row_frame: self.on_row_enter(f))
            widget.bind('<Leave>', lambda e, f=row_frame, c=bg_color: self.on_row_leave(f, c))
    
    def on_row_enter(self, frame):
        """On mouse enter on the row"""
        frame.config(relief=tk.SOLID, borderwidth=2)
    
    def on_row_leave(self, frame, original_color):
        """On mouse leave from the row"""
        frame.config(relief=tk.RAISED, borderwidth=1)
    
    def select_rating(self, points):
        """Process the rating selection"""
        if isinstance(points, int):
            rating = points
        else:
            # For ranges (e.g., "7-8") take the lowest value
            parts = str(points).split('-')
            if len(parts) == 2:
                rating = int(parts[0])
            else:
                rating = int(parts[0])
        
        self.result = rating
        self.dialog.destroy()
    
    def cancel(self):
        """Cancel the dialog"""
        self.result = None
        self.dialog.destroy()
    
    def show(self):
        """Show the dialog and wait for the result"""
        self.dialog.wait_window()
        return self.result


def get_rating_description(rating):
    """
    Get the rating description for a given score
    
    Args:
        rating: Rating (0-10)
    
    Returns:
        Dictionary with points, levels, and description or None if not found
    """
    for level in RatingTableDialog.RATING_LEVELS:
        points = level['points']
        if isinstance(points, int):
            if rating == points:
                return level
        else:
            # Range
            parts = str(points).split('-')
            if len(parts) == 2:
                min_val = int(parts[0])
                max_val = int(parts[1])
                if min_val <= rating <= max_val:
                    return level
    
    return None
