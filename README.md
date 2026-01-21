# Question Picker

A Python GUI application for weighted random question selection with an intelligent rating system.

## Features

### Question Selection Tab
- **Weighted random selection** based on ratings
- **Multiple categories** support
- **Rating system 0-10**: Lower ratings (0 = don't know) increase selection probability for practice
- **Persistent storage**: State automatically saved to JSON
- **Rating history**: View all past ratings for each question

### Question Management Tab
- **Add questions**: Create new questions directly in the GUI
- **Remove questions**: Delete questions you don't need
- **Question details**: View complete information about selected question
- **Rating graph**: Interactive graph showing your knowledge progress over time
- **Trend analysis**: Track improvement (green trend) or decline (red trend)

## Installation

Install dependencies:

```bash
pip install matplotlib
```

Run the application:

```bash
python main.py
```

## Files

- `main.py` - Main GUI application
- `questions_data.json` - Question database
- `state.json` - Rating state (auto-generated)

## Usage

1. Select categories
2. Click "Select Random Question"
3. Rate your knowledge (0 = don't know, 10 = know well)
4. Click "Save Rating"
5. Questions with rating 0 have highest selection probability, rating 10 lowest

## Adding Custom Questions

Edit `questions_data.json`:

```json
{
  "id": "category_number",
  "category": "CategoryName",
  "number": "question_number (string)",
  "description": "Question description"
}
```
