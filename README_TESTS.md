# Test Suite for Question Picker Application

Comprehensive test suite for the question selection and rating application.

## Test Structure

### test_question_picker.py
Core application tests - `QuestionPicker` class:
- Loading and saving questions
- Rating state management
- Weight system for question selection
- Adding and removing questions
- Weight calculation based on ratings
- Category filtering
- Edge cases and boundary conditions

### test_rating_table.py
Rating table tests - `rating_table` module:
- Rating dialog creation
- Rating selection (individual values and ranges)
- Rating descriptions
- Rating level structure
- Coverage validation for all ratings 0-10
- Level overlap checks

### test_integration.py
Integration tests for the complete application:
- Complete question lifecycle
- Multi-question workflow
- Data persistence between restarts
- Weighted question selection
- Category management
- Rating and timing statistics
- Data integrity

## Running Tests

### Install dependencies
```bash
pip install pytest pytest-cov
```

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=. --cov-report=html
```

### Run specific test file
```bash
pytest test_question_picker.py
pytest test_rating_table.py
pytest test_integration.py
```

### Run specific test class
```bash
pytest test_question_picker.py::TestQuestionPicker
```

### Run specific test
```bash
pytest test_question_picker.py::TestQuestionPicker::test_add_rating
```

### Verbose output
```bash
pytest -v
```

### Show print outputs
```bash
pytest -s
```

## Test Statistics

### test_question_picker.py
- **Test count**: 35+
- **Coverage**: QuestionPicker class, data loading/saving, weight system

### test_rating_table.py
- **Test count**: 25+
- **Coverage**: RatingTableDialog, rating levels, descriptive texts

### test_integration.py
- **Test count**: 20+
- **Coverage**: End-to-end scenarios, persistence, data consistency

## Tested Functionality

### Core functionality
- [x] Loading questions from JSON
- [x] Saving rating state
- [x] Weight calculation for question selection
- [x] Weighted random selection
- [x] Adding/removing questions
- [x] Category management

### Rating system
- [x] Rating table dialog
- [x] Rating selection (0-10)
- [x] Rating ranges (1-2, 3-4, ...)
- [x] Knowledge level descriptions
- [x] Rating validation

### Timing
- [x] Response time measurement
- [x] Saving time with ratings
- [x] Time statistics

### Persistence
- [x] Saving to JSON
- [x] Loading from JSON
- [x] Error handling
- [x] Data migration

### Edge cases
- [x] Empty files
- [x] Corrupted data
- [x] Boundary values
- [x] Large datasets

## Test Usage Examples

### TDD workflow
```python
# 1. Write test for new feature
def test_new_feature(picker):
    result = picker.new_feature()
    assert result == expected_value

# 2. Run test (fail)
# pytest test_question_picker.py::test_new_feature

# 3. Implement feature

# 4. Run test again (pass)
```

### Test debugging
```python
# Use pytest --pdb to enter debugger on failure
pytest --pdb test_question_picker.py

# Or add breakpoint in test
def test_something():
    import pdb; pdb.set_trace()
    # ... test code
```

## Continuous Integration

Tests are ready for CI/CD pipeline:

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
      - run: pip install -r requirements.txt
      - run: pytest --cov=. --cov-report=xml
```

## Future Test Extensions

### Planned tests
- [ ] GUI tests (with pytest-qt)
- [ ] Performance tests
- [ ] Load tests (large question sets)
- [ ] Data export/import tests
- [ ] Graph tests (matplotlib)

### Test metrics
- **Current coverage**: ~85%
- **Target**: 95%+

## Known Issues

### GUI tests
GUI tests require display server. For headless testing:
```bash
xvfb-run pytest test_gui.py  # Linux
```

### Tkinter tests
Some Tkinter tests may fail in CI without X server:
- Use pytest fixtures with proper cleanup
- Test logic separately from GUI

## Contributing

When adding new features:
1. Write tests first (TDD)
2. Ensure coverage >= 80%
3. Test edge cases
4. Document complex tests

## Troubleshooting

### Import errors
```bash
# Add current directory to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:."
pytest
```

### Tkinter not available
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS
brew install python-tk
```

### Pytest doesn't find tests
```bash
# Make sure files start with 'test_'
# And functions/methods start with 'test_'
```
