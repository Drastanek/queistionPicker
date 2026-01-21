"""
Data models for Question Picker application
"""
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class Question:
    """Question representation"""
    id: str
    category: str
    number: int
    description: str
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Question':
        """Create Question from dictionary"""
        return cls(
            id=data['id'],
            category=data['category'],
            number=data['number'],
            description=data['description']
        )
    
    def to_dict(self) -> dict:
        """Convert Question to dictionary"""
        return {
            'id': self.id,
            'category': self.category,
            'number': self.number,
            'description': self.description
        }


@dataclass
class Rating:
    """Rating representation"""
    rating: int
    timestamp: str
    time_seconds: Optional[float] = None
    note: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Rating':
        """Create Rating from dictionary"""
        return cls(
            rating=data['rating'],
            timestamp=data['timestamp'],
            time_seconds=data.get('time_seconds'),
            note=data.get('note')
        )
    
    def to_dict(self) -> dict:
        """Convert Rating to dictionary"""
        result = {
            'rating': self.rating,
            'timestamp': self.timestamp
        }
        if self.time_seconds is not None:
            result['time_seconds'] = self.time_seconds
        if self.note:
            result['note'] = self.note
        return result


@dataclass
class QuestionState:
    """Question state - ratings and history"""
    ratings: List[Rating] = field(default_factory=list)
    last_rating: Optional[int] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'QuestionState':
        """Create QuestionState from dictionary"""
        ratings = [Rating.from_dict(r) for r in data.get('ratings', [])]
        return cls(
            ratings=ratings,
            last_rating=data.get('last_rating')
        )
    
    def to_dict(self) -> dict:
        """Convert QuestionState to dictionary"""
        return {
            'ratings': [r.to_dict() for r in self.ratings],
            'last_rating': self.last_rating
        }
    
    def add_rating(self, rating: int, time_seconds: Optional[float] = None, 
                   note: Optional[str] = None) -> None:
        """Add new rating"""
        timestamp = datetime.now().isoformat()
        new_rating = Rating(
            rating=rating,
            timestamp=timestamp,
            time_seconds=time_seconds,
            note=note
        )
        self.ratings.append(new_rating)
        self.last_rating = rating
