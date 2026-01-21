"""
Graphs for visualizing ratings and time
"""
from matplotlib.figure import Figure
from models import QuestionState


class GraphManager:
    """Graph manager for displaying progress"""
    
    @staticmethod
    def plot_rating_history(ax, fig, canvas, question_state: QuestionState, dark_mode=False):
        """Draw rating graph by answer order"""
        ratings = question_state.ratings
        
        if dark_mode:
            bg_color = '#1e1e1e'
            fg_color = '#e0e0e0'
            grid_color = '#444'
            line_color = '#4db8ff'
        else:
            bg_color = '#ffffff'
            fg_color = '#000000'
            grid_color = '#ccc'
            line_color = '#2E86AB'
        
        fig.patch.set_facecolor(bg_color)
        ax.set_facecolor(bg_color)
        
        ax.clear()
        
        if not ratings:
            ax.text(0.5, 0.5, 'No ratings', 
                        ha='center', va='center', fontsize=10, color=fg_color)
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
        else:
            indices = list(range(1, len(ratings) + 1))
            values = [r.rating for r in ratings]
            
            ax.plot(indices, values, marker='o', linestyle='-', 
                        linewidth=2, markersize=6, color=line_color)
            
            ax.axhline(y=5, color=grid_color, linestyle='--', alpha=0.5, linewidth=1)
            ax.axhline(y=0, color='red', linestyle='--', alpha=0.5, linewidth=1)
            ax.axhline(y=10, color='green', linestyle='--', alpha=0.5, linewidth=1)
            
            ax.set_xlabel('Answer order', fontsize=9, color=fg_color)
            ax.set_ylabel('Rating', fontsize=9, color=fg_color)
            ax.set_ylim(-0.5, 10.5)
            ax.grid(True, alpha=0.3, color=grid_color)
            ax.tick_params(colors=fg_color)
            ax.spines['bottom'].set_color(fg_color)
            ax.spines['top'].set_color(fg_color)
            ax.spines['left'].set_color(fg_color)
            ax.spines['right'].set_color(fg_color)
            
            ax.set_xticks(indices)
            
            if len(values) > 1:
                trend = values[-1] - values[0]
                color = 'green' if trend > 0 else 'red' if trend < 0 else 'gray'
                trend_text = f"Trend: {trend:+.1f}"
                ax.text(0.02, 0.98, trend_text, transform=ax.transAxes,
                           fontsize=9, verticalalignment='top', color=fg_color,
                           bbox=dict(boxstyle='round', facecolor=color, alpha=0.3))
        
        fig.tight_layout()
        canvas.draw()
    
    @staticmethod
    def plot_time_history(ax, fig, canvas, question_state: QuestionState, dark_mode=False):
        """Draw time graph by answer order"""
        ratings = question_state.ratings
        
        timed_ratings = [r for r in ratings if r.time_seconds is not None]
        
        if dark_mode:
            bg_color = '#1e1e1e'
            fg_color = '#e0e0e0'
            grid_color = '#404040'
            line_color = '#d946ef'
        else:
            bg_color = '#ffffff'
            fg_color = '#000000'
            grid_color = '#cccccc'
            line_color = '#A23B72'
        
        ax.clear()
        fig.patch.set_facecolor(bg_color)
        ax.set_facecolor(bg_color)
        
        if not timed_ratings:
            ax.text(0.5, 0.5, 'No time records', 
                            ha='center', va='center', fontsize=10, color=fg_color)
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
        else:
            indices = list(range(1, len(timed_ratings) + 1))
            times_minutes = [r.time_seconds / 60 for r in timed_ratings]
            
            ax.plot(indices, times_minutes, marker='o', linestyle='-', 
                            linewidth=2, markersize=6, color=line_color)
            
            avg_time = sum(times_minutes) / len(times_minutes)
            ax.axhline(y=avg_time, color=grid_color, linestyle='--', 
                               alpha=0.5, linewidth=1, label=f'Average: {avg_time:.1f} min')
            
            ax.set_xlabel('Answer order', fontsize=9, color=fg_color)
            ax.set_ylabel('Time (minutes)', fontsize=9, color=fg_color)
            ax.grid(True, alpha=0.3, color=grid_color)
            ax.tick_params(colors=fg_color)
            ax.spines['bottom'].set_color(fg_color)
            ax.spines['top'].set_color(fg_color)
            ax.spines['left'].set_color(fg_color)
            ax.spines['right'].set_color(fg_color)
            
            legend = ax.legend(fontsize=8)
            legend.get_frame().set_facecolor(bg_color)
            legend.get_frame().set_edgecolor(fg_color)
            for text in legend.get_texts():
                text.set_color(fg_color)
            
            ax.set_xticks(indices)
            
            if len(times_minutes) > 1:
                trend = times_minutes[-1] - times_minutes[0]
                color = 'green' if trend < 0 else 'red' if trend > 0 else 'gray'
                trend_text = f"Trend: {trend:+.1f} min"
                ax.text(0.02, 0.98, trend_text, transform=ax.transAxes,
                               fontsize=9, verticalalignment='top', color=fg_color,
                               bbox=dict(boxstyle='round', facecolor=color, alpha=0.3))
        
        fig.tight_layout()
        canvas.draw()
