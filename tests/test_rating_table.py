import pytest
import tkinter as tk
from gui.rating_table import RatingTableDialog, get_rating_description


@pytest.fixture
def root():
    """Create root Tkinter window for tests"""
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("Tkinter not properly configured")
    yield root
    try:
        root.destroy()
    except:
        pass


@pytest.mark.gui
class TestRatingTableDialog:
    
    def test_dialog_creation(self, root):
        """Test dialog creation"""
        dialog = RatingTableDialog(root, current_rating=5)
        assert dialog.dialog is not None
        assert dialog.current_rating == 5
        dialog.dialog.destroy()
    
    def test_dialog_with_no_rating(self, root):
        """Test dialog without current rating"""
        dialog = RatingTableDialog(root, current_rating=None)
        assert dialog.current_rating is None
        dialog.dialog.destroy()
    
    def test_rating_levels_structure(self):
        """Test rating levels structure"""
        levels = RatingTableDialog.RATING_LEVELS
        
        assert len(levels) == 7
        
        # Verify structure of each level
        for level in levels:
            assert 'points' in level
            assert 'level' in level
            assert 'description' in level
    
    def test_rating_levels_points(self):
        """Test point values in levels"""
        levels = RatingTableDialog.RATING_LEVELS
        expected_points = [0, '1-2', '3-4', '5-6', '7-8', 9, 10]
        
        for i, level in enumerate(levels):
            assert level['points'] == expected_points[i]
    
    def test_select_rating_single_value(self, root):
        """Test selection of simple rating (0, 9, 10)"""
        dialog = RatingTableDialog(root, current_rating=5)
        
        dialog.select_rating(0)
        assert dialog.result == 0
        
        dialog2 = RatingTableDialog(root, current_rating=5)
        dialog2.select_rating(10)
        assert dialog2.result == 10
    
    def test_select_rating_range_value(self, root):
        """Test selection of rating from range (1-2, 3-4, etc.)"""
        dialog = RatingTableDialog(root, current_rating=5)
        
        # Test range 7-8 -> should return 7 (lowest)
        dialog.select_rating('7-8')
        assert dialog.result == 7
    
    def test_select_rating_all_ranges(self, root):
        """Test all rating ranges"""
        test_cases = [
            ('1-2', 1),
            ('3-4', 3),
            ('5-6', 5),
            ('7-8', 7)
        ]
        
        for points, expected in test_cases:
            dialog = RatingTableDialog(root, current_rating=5)
            dialog.select_rating(points)
            assert dialog.result == expected, f"For {points} expected {expected}, got {dialog.result}"
            dialog.dialog.destroy()
    
    def test_cancel_dialog(self, root):
        """Test dialog cancel"""
        dialog = RatingTableDialog(root, current_rating=5)
        dialog.cancel()
        assert dialog.result is None


class TestGetRatingDescription:
    
    def test_get_description_for_zero(self):
        """Test description for rating 0"""
        desc = get_rating_description(0)
        assert desc is not None
        assert desc['points'] == 0
        assert desc['level'] == 'Tabula rasa'
    
    def test_get_description_for_range_1_2(self):
        """Test description for rating 1-2"""
        desc1 = get_rating_description(1)
        desc2 = get_rating_description(2)
        
        assert desc1 is not None
        assert desc2 is not None
        assert desc1['points'] == '1-2'
        assert desc2['points'] == '1-2'
        assert desc1['level'] == 'Tušení souvislostí'
    
    def test_get_description_for_range_3_4(self):
        """Test description for rating 3-4"""
        desc3 = get_rating_description(3)
        desc4 = get_rating_description(4)
        
        assert desc3['points'] == '3-4'
        assert desc4['points'] == '3-4'
        assert desc3['level'] == 'Povrchní znalost'
    
    def test_get_description_for_range_5_6(self):
        """Test description for rating 5-6"""
        desc5 = get_rating_description(5)
        desc6 = get_rating_description(6)
        
        assert desc5['points'] == '5-6'
        assert desc6['points'] == '5-6'
        assert desc5['level'] == 'Základní přehled'
    
    def test_get_description_for_range_7_8(self):
        """Test description for rating 7-8"""
        desc7 = get_rating_description(7)
        desc8 = get_rating_description(8)
        
        assert desc7['points'] == '7-8'
        assert desc8['points'] == '7-8'
        assert desc7['level'] == 'Solidní znalost'
    
    def test_get_description_for_nine(self):
        """Test description for rating 9"""
        desc = get_rating_description(9)
        assert desc is not None
        assert desc['points'] == 9
        assert desc['level'] == 'Velmi dobrá znalost'
    
    def test_get_description_for_ten(self):
        """Test description for rating 10"""
        desc = get_rating_description(10)
        assert desc is not None
        assert desc['points'] == 10
        assert desc['level'] == 'Expert (Mastery)'
    
    def test_get_description_for_invalid_rating(self):
        """Test description for invalid rating"""
        desc = get_rating_description(11)
        assert desc is None
        
        desc = get_rating_description(-1)
        assert desc is None
    
    def test_all_ratings_have_description(self):
        """Test that all ratings 0-10 have description"""
        for rating in range(11):
            desc = get_rating_description(rating)
            assert desc is not None, f"Rating {rating} has no description"
            assert 'level' in desc
            assert 'description' in desc


class TestRatingTableLevels:
    
    def test_tabula_rasa_level(self):
        """Test Tabula rasa level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_0 = levels[0]
        
        assert level_0['points'] == 0
        assert level_0['level'] == 'Tabula rasa'
        assert 'fatální chyby' in level_0['description']
    
    def test_tuseni_souvislosti_level(self):
        """Test Tušení souvislostí level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_1_2 = levels[1]
        
        assert level_1_2['points'] == '1-2'
        assert level_1_2['level'] == 'Tušení souvislostí'
        assert 'Povědomí o existenci' in level_1_2['description']
    
    def test_povrchni_znalost_level(self):
        """Test Povrchní znalost level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_3_4 = levels[2]
        
        assert level_3_4['points'] == '3-4'
        assert level_3_4['level'] == 'Povrchní znalost'
    
    def test_zakladni_prehled_level(self):
        """Test Základní přehled level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_5_6 = levels[3]
        
        assert level_5_6['points'] == '5-6'
        assert level_5_6['level'] == 'Základní přehled'
        assert 'Hranice úspěšnosti' in level_5_6['description']
    
    def test_solidni_znalost_level(self):
        """Test Solidní znalost level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_7_8 = levels[4]
        
        assert level_7_8['points'] == '7-8'
        assert level_7_8['level'] == 'Solidní znalost'
        assert 'odborné terminologie' in level_7_8['description']
    
    def test_velmi_dobra_znalost_level(self):
        """Test Velmi dobrá znalost level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_9 = levels[5]
        
        assert level_9['points'] == 9
        assert level_9['level'] == 'Velmi dobrá znalost'
        assert 'komplexní' in level_9['description']
    
    def test_expert_level(self):
        """Test Expert level"""
        levels = RatingTableDialog.RATING_LEVELS
        level_10 = levels[6]
        
        assert level_10['points'] == 10
        assert level_10['level'] == 'Expert (Mastery)'
        assert 'Dokonalá shoda' in level_10['description']


class TestRatingTableEdgeCases:
    
    def test_select_rating_with_invalid_format(self, root):
        """Test selecting rating with invalid format"""
        dialog = RatingTableDialog(root, current_rating=5)
        
        # Test with number as string
        dialog.select_rating('5')
        # Should work because it converts to int
        assert dialog.result is not None
    
    def test_rating_description_boundary_values(self):
        """Test boundary values for get_rating_description"""
        # Lower boundary
        assert get_rating_description(0) is not None
        
        # Upper boundary
        assert get_rating_description(10) is not None
        
        # Out of range
        assert get_rating_description(-1) is None
        assert get_rating_description(11) is None
        assert get_rating_description(100) is None
    
    def test_rating_levels_completeness(self):
        """Test that rating levels cover entire range 0-10"""
        levels = RatingTableDialog.RATING_LEVELS
        covered_ratings = set()
        
        for level in levels:
            points = level['points']
            if isinstance(points, int):
                covered_ratings.add(points)
            else:
                # Range
                parts = str(points).split('-')
                if len(parts) == 2:
                    for i in range(int(parts[0]), int(parts[1]) + 1):
                        covered_ratings.add(i)
        
        # Verify all values 0-10 are covered
        assert covered_ratings == set(range(11))
    
    def test_rating_levels_no_overlap(self):
        """Test that rating levels do not overlap"""
        levels = RatingTableDialog.RATING_LEVELS
        all_ratings = []
        
        for level in levels:
            points = level['points']
            if isinstance(points, int):
                all_ratings.append(points)
            else:
                parts = str(points).split('-')
                if len(parts) == 2:
                    all_ratings.extend(range(int(parts[0]), int(parts[1]) + 1))
        
        # No duplicates = no overlap
        assert len(all_ratings) == len(set(all_ratings))
