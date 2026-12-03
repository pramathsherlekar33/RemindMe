document.addEventListener("DOMContentLoaded", () => {
    const clockEl = document.getElementById("live-clock");
    const notifBtn = document.getElementById("enable-notif-btn");
    const notifStatus = document.getElementById("notif-status");
    const toastContainer = document.getElementById("in-app-toast-container");

    // Keep track of which reminder IDs already notified this session
    const notifiedIds = new Set();

    // 1. Live Clock in Top Bar
    function updateClock() {
        if (!clockEl) return;
        const now = new Date();
        clockEl.textContent = now.toLocaleString("en-IN", {
            weekday: "short",
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit"
        });
    }
    updateClock();
    setInterval(updateClock, 1000);

    // 2. Browser Notification Permission Handling
    function updatePermissionUI() {
        if (!("Notification" in window)) {
            notifStatus.textContent = "Browser alerts unsupported";
            return;
        }
        if (Notification.permission === "granted") {
            notifStatus.textContent = "Browser alerts: Active";
            notifBtn.textContent = "Alerts Enabled";
        } else if (Notification.permission === "denied") {
            notifStatus.textContent = "Browser alerts: Blocked";
        } else {
            notifStatus.textContent = "Click above to allow alerts";
        }
    }

    if (notifBtn) {
        updatePermissionUI();
        notifBtn.addEventListener("click", () => {
            if (!("Notification" in window)) return;
            Notification.requestPermission().then(() => {
                updatePermissionUI();
                checkDueReminders();
            });
        });
    }

    // 3. Display In-App Toast & Native Browser Notification
    function triggerNotification(reminder, label) {
        const key = `${label}-${reminder.id}`;
        if (notifiedIds.has(key)) return;
        notifiedIds.add(key);

        // In-App Toast Banner
        if (toastContainer) {
            const toast = document.createElement("div");
            toast.className = "in-app-toast";
            toast.innerHTML = `
                <strong>${label}: ${reminder.title}</strong>
                <span>${reminder.category} • ${reminder.date} at ${reminder.time}</span>
            `;
            toastContainer.appendChild(toast);

            // Auto-hide toast after 8 seconds
            setTimeout(() => {
                toast.remove();
            }, 8000);
        }

        // Native Browser Notification
        if ("Notification" in window && Notification.permission === "granted") {
            new Notification(`RemindMe — ${label}`, {
                body: `${reminder.title} (${reminder.category}) scheduled for ${reminder.time}`
            });
        }
    }

    // 4. Check Flask API for Due or Overdue Reminders
    async function checkDueReminders() {
        try {
            const response = await fetch("/api/due-notifications");
            if (!response.ok) return;
            const data = await response.json();

            const now = new Date();
            const currentHHMM = now.toTimeString().slice(0, 5); // "HH:MM"

            // Notify if a reminder scheduled for today matches the current minute
            (data.due_today || []).forEach((r) => {
                if (r.time === currentHHMM) {
                    triggerNotification(r, "Due Now");
                }
            });

            // Notify once per session for overdue reminders
            (data.overdue || []).forEach((r) => {
                triggerNotification(r, "Overdue Reminder");
            });
        } catch (err) {
            console.error("Notification check failed:", err);
        }
    }

    // Run immediately on page load, then every 30 seconds
    checkDueReminders();
    setInterval(checkDueReminders, 30000);
});