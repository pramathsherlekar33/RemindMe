from datetime import datetime, timedelta
from reminder import Reminder
from storage import load_data, save_data


class ReminderManager:
    """Manages all reminder operations, filtering, searching, and statistics."""

    def __init__(self):
        self.reminders = []
        self.load_reminders()

    def load_reminders(self):
        """Loads dictionaries from JSON and converts them into a list of Reminder objects."""
        raw_data = load_data()
        self.reminders = [Reminder.from_dict(item) for item in raw_data]

    def save_reminders(self):
        """Converts all Reminder objects into dictionaries and saves them to JSON."""
        data_to_save = [r.to_dict() for r in self.reminders]
        return save_data(data_to_save)

    def _generate_id(self):
        """Generates a unique numeric ID for a new reminder."""
        if not self.reminders:
            return 1
        return max(r.id for r in self.reminders) + 1

    # --- CRUD OPERATIONS (Create, Read, Update, Delete) ---

    def add_reminder(self, title, category, date, time, priority, notes=""):
        """Creates a new Reminder, adds it to the list, and saves to JSON."""
        new_id = self._generate_id()
        new_reminder = Reminder(
            id=new_id,
            title=title.strip(),
            category=category,
            date=date,
            time=time,
            priority=priority,
            notes=notes.strip(),
            completed=False
        )
        self.reminders.append(new_reminder)
        self.save_reminders()
        return new_reminder

    def get_all_reminders(self):
        """Returns all reminders sorted chronologically by date and time."""
        return sorted(self.reminders, key=lambda r: r.get_datetime())

    def get_reminder_by_id(self, reminder_id):
        """Finds and returns a single reminder by its ID, or None if not found."""
        for r in self.reminders:
            if r.id == reminder_id:
                return r
        return None

    def edit_reminder(self, reminder_id, title, category, date, time, priority, notes):
        """Updates an existing reminder's fields and saves changes."""
        reminder = self.get_reminder_by_id(reminder_id)
        if reminder:
            reminder.title = title.strip()
            reminder.category = category
            reminder.date = date
            reminder.time = time
            reminder.priority = priority
            reminder.notes = notes.strip()
            self.save_reminders()
            return True
        return False

    def delete_reminder(self, reminder_id):
        """Removes a reminder from the list by ID and saves changes."""
        reminder = self.get_reminder_by_id(reminder_id)
        if reminder:
            self.reminders.remove(reminder)
            self.save_reminders()
            return True
        return False

    def mark_as_completed(self, reminder_id):
        """Marks a reminder as completed and saves changes."""
        reminder = self.get_reminder_by_id(reminder_id)
        if reminder:
            reminder.mark_completed()
            self.save_reminders()
            return True
        return False

    # --- FILTERING & SEARCHING ---

    def get_upcoming_reminders(self):
        """Returns incomplete reminders whose date and time are in the future."""
        now = datetime.now()
        upcoming = [r for r in self.reminders if not r.completed and r.get_datetime() >= now]
        return sorted(upcoming, key=lambda r: r.get_datetime())

    def get_overdue_reminders(self):
        """Returns incomplete reminders whose date and time have already passed."""
        now = datetime.now()
        overdue = [r for r in self.reminders if not r.completed and r.get_datetime() < now]
        return sorted(overdue, key=lambda r: r.get_datetime())

    def get_completed_reminders(self):
        """Returns all completed reminders."""
        completed = [r for r in self.reminders if r.completed]
        return sorted(completed, key=lambda r: r.get_datetime(), reverse=True)

    def get_due_today(self):
        """Returns incomplete reminders scheduled for today's date."""
        today_str = datetime.now().strftime("%Y-%m-%d")
        due_today = [r for r in self.reminders if not r.completed and r.date == today_str]
        return sorted(due_today, key=lambda r: r.get_datetime())

    def get_due_next_few_days(self, days=3):
        """Returns incomplete reminders due from tomorrow up to the next N days."""
        now = datetime.now()
        today_str = now.strftime("%Y-%m-%d")
        future_limit = now + timedelta(days=days)

        soon = [
            r for r in self.reminders
            if not r.completed
            and r.date != today_str
            and now < r.get_datetime() <= future_limit
        ]
        return sorted(soon, key=lambda r: r.get_datetime())

    def search_reminders(self, query):
        """Searches reminders by title, category, or notes (case-insensitive)."""
        q = query.strip().lower()
        if not q:
            return self.get_all_reminders()

        results = [
            r for r in self.reminders
            if q in r.title.lower()
            or q in r.category.lower()
            or q in r.notes.lower()
        ]
        return sorted(results, key=lambda r: r.get_datetime())

    # --- DASHBOARD STATISTICS ---

    def get_statistics(self):
        """Returns a dictionary of counts for the dashboard cards."""
        return {
            "total": len(self.reminders),
            "upcoming": len(self.get_upcoming_reminders()),
            "overdue": len(self.get_overdue_reminders()),
            "completed": len(self.get_completed_reminders()),
            "due_today": len(self.get_due_today()),
            "due_soon": len(self.get_due_next_few_days(3))
        }