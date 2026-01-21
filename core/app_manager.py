"""
Application manager - manages question sets and application startup
"""
import tkinter as tk
from pathlib import Path
from typing import Optional, Dict
from gui.set_selector import QuestionSetManager, SetSelectorDialog


class ApplicationManager:
    """Application manager - controls set selection and GUI startup"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.sets_file = self.data_dir / "question_sets.json"
        self.set_manager = QuestionSetManager(self.sets_file)
        self.current_root: Optional[tk.Tk] = None
    
    def get_selected_set(self) -> Optional[Dict]:
        """Get selected set - either last used or let user select"""
        selected_set_id = self.set_manager.last_selected
        
        if not selected_set_id or not self.set_manager.get_set_by_id(selected_set_id):
            selected_set_id = self._show_selection_dialog()
            
            if not selected_set_id:
                return None
        
        return self.set_manager.get_set_by_id(selected_set_id)
    
    def _show_selection_dialog(self) -> Optional[str]:
        """Show dialog for set selection"""
        temp_root = None
        if not self.current_root:
            temp_root = tk.Tk()
            temp_root.withdraw()
        
        selector = SetSelectorDialog(self.current_root or temp_root, self.set_manager)
        result = selector.show()
        
        if temp_root:
            try:
                temp_root.destroy()
            except tk.TclError:
                pass
        
        return result
    
    def show_change_set_dialog(self) -> Optional[Dict]:
        """Show dialog for changing set (called from GUI)"""
        selected_set_id = self._show_selection_dialog()
        if selected_set_id:
            return self.set_manager.get_set_by_id(selected_set_id)
        return None
    
    def start_gui(self, selected_set: Dict) -> None:
        """Start GUI with selected set"""
        from gui.main_window import QuestionPickerGUI
        
        root = tk.Tk()
        self.current_root = root
        
        app = QuestionPickerGUI(
            root,
            questions_filename=selected_set['questions_file'],
            state_filename=selected_set['state_file'],
            set_name=selected_set['name'],
            app_manager=self
        )
        
        root.mainloop()
        self.current_root = None
    
    def restart_with_new_set(self, selected_set: Dict) -> None:
        """Restart application with new set"""
        if self.current_root:
            try:
                if self.current_root.winfo_exists():
                    self.current_root.quit()
                    self.current_root.destroy()
            except tk.TclError:
                pass
            self.current_root = None
        
        self.start_gui(selected_set)
    
    def run(self) -> None:
        """Main method for starting application"""
        try:
            selected_set = self.get_selected_set()
            
            if not selected_set:
                return
            
            self.start_gui(selected_set)
            
        except Exception as e:
            print(f"Error starting: {e}")
            import traceback
            traceback.print_exc()
