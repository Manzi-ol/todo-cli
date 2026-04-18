#!/usr/bin/env python3
"""
Todo CLI - A command-line task manager that saves to JSON.
Part of Manzi's 100 GitHub Projects Roadmap (#05)
"""

import argparse
import json
import os
import sys
from datetime import date, datetime
from pathlib import Path

# ── ANSI color codes ──────────────────────────────────────────────────────────
RESET   = "\033[0m"
BOLD    = "\033[1m"
RED     = "\033[91m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
CYAN    = "\033[96m"
MAGENTA = "\033[95m"
WHITE   = "\033[97m"
DIM     = "\033[2m"

DATA_FILE = Path.home() / ".todo_data.json"

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2, "none": 3}
PRIORITY_COLOR = {
    "high":   YELLOW + BOLD,
    "medium": MAGENTA,
    "low":    DIM,
    "none":   "",
}


# ── Data helpers ──────────────────────────────────────────────────────────────

def load_tasks() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"{RED}Warning: Could not read data file. Starting fresh.{RESET}")
        return []


def save_tasks(tasks: list[dict]) -> None:
    try:
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
    except OSError as e:
        print(f"{RED}Error saving tasks: {e}{RESET}")
        sys.exit(1)


def next_id(tasks: list[dict]) -> int:
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks: list[dict], task_id: int) -> dict | None:
    for t in tasks:
        if t["id"] == task_id:
            return t
    return None


def today_str() -> str:
    return date.today().isoformat()


def is_overdue(task: dict) -> bool:
    if task.get("status") == "done" or not task.get("due"):
        return False
    return task["due"] < today_str()


def is_due_today(task: dict) -> bool:
    return task.get("due") == today_str() and task.get("status") != "done"


# ── Display helpers ───────────────────────────────────────────────────────────

def fmt_status(task: dict) -> str:
    if task["status"] == "done":
        return f"{GREEN}✔ done   {RESET}"
    if is_overdue(task):
        return f"{RED}✘ overdue{RESET}"
    return f"{CYAN}○ pending{RESET}"


def fmt_priority(priority: str) -> str:
    color = PRIORITY_COLOR.get(priority, "")
    label = f"{priority:<6}" if priority != "none" else "  —   "
    return f"{color}{label}{RESET}"


def fmt_due(task: dict) -> str:
    due = task.get("due", "")
    if not due:
        return f"{DIM}    —    {RESET}"
    if is_overdue(task):
        return f"{RED}{due}{RESET}"
    if is_due_today(task):
        return f"{YELLOW}{due}{RESET}"
    return due


def print_table(tasks: list[dict]) -> None:
    if not tasks:
        print(f"{DIM}No tasks to display.{RESET}")
        return

    header = (
        f"  {BOLD}{CYAN}{'ID':<4}{RESET} "
        f"{BOLD}{'Status':<16}{RESET} "
        f"{BOLD}{'Priority':<10}{RESET} "
        f"{BOLD}{'Task':<40}{RESET} "
        f"{BOLD}{'Due Date'}{RESET}"
    )
    sep = f"  {DIM}{'─'*4}  {'─'*14}  {'─'*8}  {'─'*40}  {'─'*10}{RESET}"

    print(header)
    print(sep)

    for t in tasks:
        task_text = t["text"]
        if len(task_text) > 40:
            task_text = task_text[:37] + "..."

        color = ""
        if t["status"] == "done":
            color = GREEN + DIM
        elif is_overdue(t):
            color = RED

        id_str   = f"{CYAN}{t['id']:<4}{RESET}"
        stat_str = fmt_status(t)
        pri_str  = fmt_priority(t.get("priority", "none"))
        text_str = f"{color}{task_text:<40}{RESET}"
        due_str  = fmt_due(t)

        print(f"  {id_str} {stat_str} {pri_str} {text_str} {due_str}")

    print()


# ── Commands ──────────────────────────────────────────────────────────────────

def cmd_add(args) -> None:
    tasks = load_tasks()

    # Validate due date
    due = None
    if args.due:
        try:
            datetime.strptime(args.due, "%Y-%m-%d")
            due = args.due
        except ValueError:
            print(f"{RED}Invalid date format. Use YYYY-MM-DD (e.g. 2026-04-25).{RESET}")
            sys.exit(1)

    priority = args.priority or "none"
    task = {
        "id":       next_id(tasks),
        "text":     args.text,
        "status":   "pending",
        "priority": priority,
        "due":      due,
        "created":  today_str(),
    }
    tasks.append(task)
    save_tasks(tasks)

    pri_display = f" [{PRIORITY_COLOR[priority]}{priority}{RESET}]" if priority != "none" else ""
    due_display = f" due {YELLOW}{due}{RESET}" if due else ""
    print(f"{GREEN}✔ Added task #{task['id']}:{RESET} {task['text']}{pri_display}{due_display}")


def cmd_list(args) -> None:
    tasks = load_tasks()

    if not tasks:
        print(f"{DIM}No tasks yet. Add one with: python todo.py add \"Your task\"{RESET}")
        return

    filtered = tasks

    if args.status:
        filtered = [t for t in filtered if t["status"] == args.status]
    if args.priority:
        filtered = [t for t in filtered if t.get("priority") == args.priority]
    if args.due_today:
        filtered = [t for t in filtered if is_due_today(t)]

    # Sort: pending first, then by priority, then by id
    filtered.sort(key=lambda t: (
        0 if t["status"] == "pending" else 1,
        PRIORITY_ORDER.get(t.get("priority", "none"), 3),
        t["id"]
    ))

    label = f"{BOLD}All Tasks{RESET}"
    if args.status:
        label = f"{BOLD}Tasks — status: {args.status}{RESET}"
    elif args.priority:
        label = f"{BOLD}Tasks — priority: {args.priority}{RESET}"
    elif args.due_today:
        label = f"{BOLD}Tasks due today{RESET}"

    print(f"\n  {label}\n")
    print_table(filtered)

    total = len(filtered)
    print(f"  {DIM}{total} task{'s' if total != 1 else ''} shown.{RESET}\n")


def cmd_done(args) -> None:
    tasks = load_tasks()
    task = find_task(tasks, args.id)

    if not task:
        print(f"{RED}No task with ID {args.id}.{RESET}")
        sys.exit(1)

    if task["status"] == "done":
        print(f"{YELLOW}Task #{args.id} is already marked done.{RESET}")
        return

    task["status"] = "done"
    task["completed"] = today_str()
    save_tasks(tasks)
    print(f"{GREEN}✔ Task #{args.id} marked as done:{RESET} {task['text']}")


def cmd_delete(args) -> None:
    tasks = load_tasks()
    task = find_task(tasks, args.id)

    if not task:
        print(f"{RED}No task with ID {args.id}.{RESET}")
        sys.exit(1)

    tasks.remove(task)
    save_tasks(tasks)
    print(f"{RED}✘ Deleted task #{args.id}:{RESET} {task['text']}")


def cmd_clear_done(args) -> None:
    tasks = load_tasks()
    done_tasks = [t for t in tasks if t["status"] == "done"]

    if not done_tasks:
        print(f"{DIM}No completed tasks to clear.{RESET}")
        return

    tasks = [t for t in tasks if t["status"] != "done"]
    save_tasks(tasks)
    print(f"{GREEN}✔ Cleared {len(done_tasks)} completed task{'s' if len(done_tasks) != 1 else ''}.{RESET}")


def cmd_edit(args) -> None:
    tasks = load_tasks()
    task = find_task(tasks, args.id)

    if not task:
        print(f"{RED}No task with ID {args.id}.{RESET}")
        sys.exit(1)

    old_text = task["text"]
    task["text"] = args.text
    save_tasks(tasks)
    print(f"{CYAN}✎ Updated task #{args.id}:{RESET}")
    print(f"  {DIM}Before:{RESET} {old_text}")
    print(f"  {GREEN}After: {RESET} {task['text']}")


def cmd_stats(args) -> None:
    tasks = load_tasks()

    total    = len(tasks)
    done     = sum(1 for t in tasks if t["status"] == "done")
    pending  = sum(1 for t in tasks if t["status"] == "pending")
    overdue  = sum(1 for t in tasks if is_overdue(t))
    due_today_count = sum(1 for t in tasks if is_due_today(t))
    high_pri = sum(1 for t in tasks if t.get("priority") == "high" and t["status"] != "done")

    pct = int((done / total * 100)) if total else 0
    bar_filled = int(pct / 5)
    bar = f"{GREEN}{'█' * bar_filled}{DIM}{'░' * (20 - bar_filled)}{RESET}"

    print(f"\n  {BOLD}Task Statistics{RESET}\n")
    print(f"  {bar}  {BOLD}{pct}%{RESET} complete\n")
    print(f"  {CYAN}Total    {RESET}  {total}")
    print(f"  {GREEN}Done     {RESET}  {done}")
    print(f"  {CYAN}Pending  {RESET}  {pending}")
    print(f"  {RED}Overdue  {RESET}  {overdue}")
    print(f"  {YELLOW}Due today{RESET}  {due_today_count}")
    print(f"  {YELLOW}High pri {RESET}  {high_pri}")
    print()


def cmd_search(args) -> None:
    tasks = load_tasks()
    keyword = args.keyword.lower()

    matches = [t for t in tasks if keyword in t["text"].lower()]

    if not matches:
        print(f"{DIM}No tasks matching \"{args.keyword}\".{RESET}")
        return

    print(f"\n  {BOLD}Search results for \"{args.keyword}\"{RESET}\n")
    print_table(matches)


# ── CLI setup ─────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo",
        description="A command-line task manager. Part of Manzi's 100 GitHub Projects Roadmap.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python todo.py add "Buy groceries"
  python todo.py add "Submit report" --priority high --due 2026-04-25
  python todo.py list
  python todo.py list --status pending
  python todo.py list --priority high
  python todo.py list --due-today
  python todo.py done 3
  python todo.py delete 5
  python todo.py edit 2 "Updated task text"
  python todo.py clear-done
  python todo.py stats
  python todo.py search "groceries"
        """,
    )

    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = True

    # add
    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("text", help="Task description")
    p_add.add_argument("--priority", choices=["high", "medium", "low"],
                       help="Task priority (high/medium/low)")
    p_add.add_argument("--due", metavar="YYYY-MM-DD", help="Due date")
    p_add.set_defaults(func=cmd_add)

    # list
    p_list = sub.add_parser("list", help="List tasks")
    p_list.add_argument("--status", choices=["pending", "done"],
                        help="Filter by status")
    p_list.add_argument("--priority", choices=["high", "medium", "low", "none"],
                        help="Filter by priority")
    p_list.add_argument("--due-today", action="store_true",
                        help="Show only tasks due today")
    p_list.set_defaults(func=cmd_list)

    # done
    p_done = sub.add_parser("done", help="Mark a task as complete")
    p_done.add_argument("id", type=int, help="Task ID to mark done")
    p_done.set_defaults(func=cmd_done)

    # delete
    p_del = sub.add_parser("delete", help="Delete a task")
    p_del.add_argument("id", type=int, help="Task ID to delete")
    p_del.set_defaults(func=cmd_delete)

    # clear-done
    p_clear = sub.add_parser("clear-done", help="Remove all completed tasks")
    p_clear.set_defaults(func=cmd_clear_done)

    # edit
    p_edit = sub.add_parser("edit", help="Edit a task's text")
    p_edit.add_argument("id", type=int, help="Task ID to edit")
    p_edit.add_argument("text", help="New task text")
    p_edit.set_defaults(func=cmd_edit)

    # stats
    p_stats = sub.add_parser("stats", help="Show task statistics")
    p_stats.set_defaults(func=cmd_stats)

    # search
    p_search = sub.add_parser("search", help="Search tasks by keyword")
    p_search.add_argument("keyword", help="Keyword to search for")
    p_search.set_defaults(func=cmd_search)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
