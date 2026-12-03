from datetime import datetime


class Reminder:
    """Represents a single personal reminder."""

    def __init__(self, id, title, category, date, time, priority, notes="", completed=False):
        self.id = id
        self.title = title
        self.category = category
        self.date = date          # Format: "YYYY-MM-DD"
        self.time = time          # Format: "HH:MM"
        self.priority = priority  # "High", "Medium", or "Low"
        self.notes = notes
        self.completed = completed

    def get_datetime(self):
        """Combines date and time strings into a Python datetime object for comparison."""
        try:
            return datetime.strptime(f"{self.date} {self.time}", "%Y-%m-%d %H:%M")
        except ValueError:
            return datetime.now()

    def mark_completed(self):
        """Marks this reminder as completed."""
        self.completed = True

    def to_dict(self):
        """Converts the Reminder object into a Python dictionary so it can be saved to JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "date": self.date,
            "time": self.time,
            "priority": self.priority,
            "notes": self.notes,
            "completed": self.completed
        }

    @classmethod
    def from_dict(cls, data):
        """Creates a Reminder object back from a dictionary loaded from JSON."""
        return cls(
            id=data.get("id"),
            title=data.get("title", ""),
            category=data.get("category", "Personal tasks"),
            date=data.get("date", ""),
            time=data.get("time", "09:00"),
            priority=data.get("priority", "Medium"),
            notes=data.get("notes", ""),
            completed=data.get("completed", False)
        )