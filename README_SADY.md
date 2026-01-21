# Multiple Question Sets

The application supports multiple question sets. Each set has its own questions and saved state.

## How It Works

On startup, a dialog allows you to select a question set. Each set has:
- Its own questions file (`*_questions.json`)
- Its own state file (`*_state.json`)
- Independent ratings and question selection

## Adding a New Set

Edit `data/question_sets.json`:

```json
{
  "sets": [
    {
      "id": "new_set",
      "name": "Set Name",
      "description": "Set description",
      "questions_file": "new_set_questions.json",
      "state_file": "new_set_state.json"
    }
  ]
}
```

Create the corresponding files in `data/`:
- `new_set_questions.json` - with structure like `questions_data.json`
- `new_set_state.json` - with structure like `state.json`

## File Structure

### Questions file (`*_questions.json`):
```json
{
  "questions": [
    {
      "id": "category_1",
      "category": "Category",
      "number": "1",
      "description": "Question text"
    }
  ]
}
```

### State file (`*_state.json`):
```json
{
  "question_states": {},
  "selected_categories": [],
  "selected_question_ids": {}
}
```

## Switching Between Sets

Restart the application and select a different set from the dialog.
The application remembers the last selected set and pre-fills it on next startup.
