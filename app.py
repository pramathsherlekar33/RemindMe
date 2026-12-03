from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from reminder_manager import ReminderManager

app = Flask(__name__)
app.secret_key = "remindme_college_project_secret_key"

manager = ReminderManager()

CATEGORIES = [
    "Appointments",
    "Assignment deadlines",
    "College fee payment dates",
    "Examinations",
    "Personal tasks"
]

PRIORITIES = ["High", "Medium", "Low"]


@app.route("/")
def dashboard():
    """Renders the main dashboard with statistics, due today, and due soon reminders."""
    manager.load_reminders()
    stats = manager.get_statistics()
    due_today = manager.get_due_today()
    due_soon = manager.get_due_next_few_days(days=3)
    overdue = manager.get_overdue_reminders()

    return render_template(
        "index.html",
        stats=stats,
        due_today=due_today,
        due_soon=due_soon,
        overdue=overdue,
        active_page="dashboard"
    )


@app.route("/reminders")
def view_reminders():
    """Displays filtered or searched reminders (all, upcoming, overdue, completed, today, soon)."""
    manager.load_reminders()
    filter_type = request.args.get("filter", "all")
    search_query = request.args.get("q", "").strip()

    if search_query:
        reminders = manager.search_reminders(search_query)
        page_title = f'Search Results for "{search_query}"'
    elif filter_type == "upcoming":
        reminders = manager.get_upcoming_reminders()
        page_title = "Upcoming Reminders"
    elif filter_type == "overdue":
        reminders = manager.get_overdue_reminders()
        page_title = "Overdue Reminders"
    elif filter_type == "completed":
        reminders = manager.get_completed_reminders()
        page_title = "Completed Reminders"
    elif filter_type == "today":
        reminders = manager.get_due_today()
        page_title = "Due Today"
    elif filter_type == "soon":
        reminders = manager.get_due_next_few_days(days=3)
        page_title = "Due Within Next 3 Days"
    else:
        reminders = manager.get_all_reminders()
        page_title = "All Reminders"

    return render_template(
        "reminders.html",
        reminders=reminders,
        page_title=page_title,
        filter_type=filter_type,
        search_query=search_query,
        active_page=filter_type if not search_query else "all"
    )


@app.route("/add", methods=["GET", "POST"])
def add_reminder():
    """Handles displaying the Add Reminder form (GET) and saving a new reminder (POST)."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Personal tasks")
        date = request.form.get("date", "")
        time = request.form.get("time", "")
        priority = request.form.get("priority", "Medium")
        notes = request.form.get("notes", "").strip()

        if not title or not date or not time:
            flash("Please fill in Title, Date, and Time.", "error")
            return redirect(url_for("add_reminder"))

        manager.add_reminder(title, category, date, time, priority, notes)
        flash("Reminder added successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template(
        "add_reminder.html",
        categories=CATEGORIES,
        priorities=PRIORITIES,
        reminder=None,
        active_page="add"
    )


@app.route("/edit/<int:reminder_id>", methods=["GET", "POST"])
def edit_reminder(reminder_id):
    """Handles displaying the Edit form pre-filled with existing data and saving updates."""
    manager.load_reminders()
    reminder = manager.get_reminder_by_id(reminder_id)

    if not reminder:
        flash("Reminder not found.", "error")
        return redirect(url_for("view_reminders"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Personal tasks")
        date = request.form.get("date", "")
        time = request.form.get("time", "")
        priority = request.form.get("priority", "Medium")
        notes = request.form.get("notes", "").strip()

        if not title or not date or not time:
            flash("Title, Date, and Time cannot be empty.", "error")
            return redirect(url_for("edit_reminder", reminder_id=reminder_id))

        manager.edit_reminder(reminder_id, title, category, date, time, priority, notes)
        flash("Reminder updated successfully!", "success")
        return redirect(url_for("view_reminders"))

    return render_template(
        "add_reminder.html",
        categories=CATEGORIES,
        priorities=PRIORITIES,
        reminder=reminder,
        active_page="all"
    )


@app.route("/complete/<int:reminder_id>", methods=["POST"])
def complete_reminder(reminder_id):
    """Marks a reminder as completed and refreshes the current page."""
    if manager.mark_as_completed(reminder_id):
        flash("Reminder marked as completed!", "success")
    else:
        flash("Could not find reminder.", "error")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/delete/<int:reminder_id>", methods=["POST"])
def delete_reminder(reminder_id):
    """Deletes a reminder and refreshes the current page."""
    if manager.delete_reminder(reminder_id):
        flash("Reminder deleted.", "success")
    else:
        flash("Could not find reminder.", "error")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/api/due-notifications")
def api_due_notifications():
    """JSON API endpoint used by JavaScript to trigger live browser and in-app notifications."""
    manager.load_reminders()
    due_today = [r.to_dict() for r in manager.get_due_today()]
    overdue = [r.to_dict() for r in manager.get_overdue_reminders()]
    return jsonify({
        "due_today": due_today,
        "overdue": overdue
    })


if __name__ == "__main__":
    app.run(debug=True)