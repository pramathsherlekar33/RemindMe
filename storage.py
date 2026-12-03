import json
import os

# Use /tmp on Vercel (serverless read-only disk), otherwise use local reminders.json
if os.environ.get("VERCEL"):
    FILE_PATH = "/tmp/reminders.json"
else:
    FILE_PATH = "reminders.json"


def load_data():
    """Reads reminders from JSON and returns a Python list of dictionaries."""
    if not os.path.exists(FILE_PATH):
        # On Vercel, seed /tmp from the bundled reminders.json if it exists
        if os.environ.get("VERCEL") and os.path.exists("reminders.json"):
            try:
                with open("reminders.json", "r", encoding="utf-8") as src:
                    initial_data = json.load(src)
                save_data(initial_data if isinstance(initial_data, list) else [])
                return initial_data if isinstance(initial_data, list) else []
            except (json.JSONDecodeError, IOError):
                pass
        save_data([])
        return []

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, IOError) as error:
        print(f"Error loading data: {error}")
        return []


def save_data(reminders_list):
    """Saves a Python list of reminder dictionaries into JSON."""
    try:
        with open(FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(reminders_list, file, indent=4)
        return True
    except IOError as error:
        print(f"Error saving data: {error}")
        return False