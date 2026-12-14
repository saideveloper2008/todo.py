#!/usr/bin/env python3
"""To-Do List Manager: a command-line app with JSON persistence.

Run:  python todo.py
Tasks are saved to tasks.json next to this script.
"""
import json
from datetime import date, datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("tasks.json")
PRIORITIES = {"1": "high", "2": "medium", "3": "low"}
RANK = {"high": 0, "medium": 1, "low": 2}


# ---------- storage ----------
def load():
    try:
        return json.loads(DATA_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save(tasks):
    DATA_FILE.write_text(json.dumps(tasks, indent=2))


# ---------- input helpers ----------
def ask_date(prompt):
    """Return a YYYY-MM-DD string, or '' if left blank."""
    while True:
        s = input(prompt).strip()
        if not s:
            return ""
        try:
            datetime.strptime(s, "%Y-%m-%d")
            return s
        except ValueError:
            print("  Please use YYYY-MM-DD (e.g. 2026-12-31).")


def ask_priority(prompt):
    """Return 'high'/'medium'/'low', or '' if left blank."""
    while True:
        s = input(prompt).strip()
        if not s:
            return ""
        if s in PRIORITIES:
            return PRIORITIES[s]
        print("  Enter 1 (high), 2 (medium) or 3 (low).")


def find_task(tasks):
    """Prompt for an ID and return the matching task, or None."""
    try:
        tid = int(input("Task ID: ").strip())
    except ValueError:
        print("  Invalid ID.")
        return None
    for t in tasks:
        if t["id"] == tid:
            return t
    print(f"  No task with ID {tid}.")
    return None


# ---------- actions ----------
def add_task(tasks):
    title = input("Title: ").strip()
    if not title:
        print("  Title cannot be empty.")
        return
    priority = ask_priority("Priority [1=high, 2=medium, 3=low] (default medium): ") or "medium"
    due = ask_date("Due date YYYY-MM-DD (optional): ")
    tid = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": tid, "title": title, "priority": priority, "due": due,
                  "done": False, "created": date.today().isoformat()})
    save(tasks)
    print(f"  Added task #{tid}.")


def view_tasks(tasks, show="all"):
    items = [t for t in tasks if show == "all"
             or (show == "pending") == (not t["done"])]
    if not items:
        print("  No tasks to show.")
        return
    items.sort(key=lambda t: (t["done"], RANK[t["priority"]], t["due"] or "9999"))
    today = date.today().isoformat()
    print(f"\n{'ID':<4}{'':<4}{'Title':<30}{'Priority':<10}{'Due':<12}")
    print("-" * 60)
    for t in items:
        mark = "[x]" if t["done"] else "[ ]"
        overdue = " (OVERDUE)" if t["due"] and t["due"] < today and not t["done"] else ""
        print(f"{t['id']:<4}{mark:<4}{t['title'][:28]:<30}{t['priority']:<10}"
              f"{t['due'] or '-':<12}{overdue}")


def update_task(tasks):
    t = find_task(tasks)
    if not t:
        return
    print("  Leave a field blank to keep its current value.")
    t["title"] = input(f"Title [{t['title']}]: ").strip() or t["title"]
    t["priority"] = ask_priority(f"Priority 1/2/3 [{t['priority']}]: ") or t["priority"]
    t["due"] = ask_date(f"Due date [{t['due'] or 'none'}]: ") or t["due"]
    save(tasks)
    print("  Task updated.")


def toggle_done(tasks):
    t = find_task(tasks)
    if t:
        t["done"] = not t["done"]
        save(tasks)
        print(f"  Task #{t['id']} marked {'complete' if t['done'] else 'pending'}.")


def delete_task(tasks):
    t = find_task(tasks)
    if t and input(f"Delete '{t['title']}'? (y/n): ").lower() == "y":
        tasks.remove(t)
        save(tasks)
        print("  Task deleted.")


def show_progress(tasks):
    total = len(tasks)
    done = sum(t["done"] for t in tasks)
    pct = int(100 * done / total) if total else 0
    bar = "#" * (pct // 5) + "-" * (20 - pct // 5)
    today = date.today().isoformat()
    overdue = sum(1 for t in tasks if not t["done"] and t["due"] and t["due"] < today)
    print(f"\n  Progress: [{bar}] {pct}%  ({done}/{total} done)")
    print(f"  Pending: {total - done}   Overdue: {overdue}")


def clear_completed(tasks):
    before = len(tasks)
    tasks[:] = [t for t in tasks if not t["done"]]
    save(tasks)
    print(f"  Removed {before - len(tasks)} completed task(s).")


# ---------- main loop ----------
MENU = """
===== TO-DO LIST =====
1. Add task
2. View all tasks
3. View pending tasks
4. View completed tasks
5. Update task
6. Mark complete / pending
7. Delete task
8. Progress summary
9. Clear completed tasks
0. Exit
"""


def main():
    tasks = load()
    actions = {
        "1": add_task,
        "2": lambda t: view_tasks(t, "all"),
        "3": lambda t: view_tasks(t, "pending"),
        "4": lambda t: view_tasks(t, "done"),
        "5": update_task,
        "6": toggle_done,
        "7": delete_task,
        "8": show_progress,
        "9": clear_completed,
    }
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action(tasks)
        else:
            print("  Invalid choice, try again.")


if __name__ == "__main__":
    main()
