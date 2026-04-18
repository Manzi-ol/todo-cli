# Todo CLI — #05 of 100 Projects Roadmap

A polished command-line task manager that saves tasks to JSON in your home directory. Supports priorities, due dates, filtering, search, and colorful ANSI output.

Part of **Manzi's 100 GitHub Projects Roadmap**.

---

## Features

- Add tasks with optional priority (`high` / `medium` / `low`) and due date
- List all tasks in a formatted table with ANSI color output
- Filter tasks by status, priority, or due today
- Mark tasks as complete
- Edit task text
- Delete individual tasks or bulk-clear all completed tasks
- Task statistics with a progress bar
- Search tasks by keyword
- Persistent storage in `~/.todo_data.json`
- Color coding: green = done, red = overdue, yellow = high priority, cyan = task IDs

---

## Usage

```bash
# Add a task
python todo.py add "Buy groceries"
python todo.py add "Submit report" --priority high --due 2026-04-25
python todo.py add "Read book" --priority low

# List tasks
python todo.py list
python todo.py list --status pending
python todo.py list --priority high
python todo.py list --due-today

# Complete a task (by ID)
python todo.py done 3

# Edit a task
python todo.py edit 2 "Buy groceries and cook dinner"

# Delete a task
python todo.py delete 5

# Remove all completed tasks
python todo.py clear-done

# Show statistics
python todo.py stats

# Search tasks
python todo.py search "groceries"
```

---

## Requirements

Python 3.10+ — no third-party packages needed. Standard library only.

---

## Data Storage

Tasks are saved to `~/.todo_data.json` in your home directory. Each task stores:
- `id` — unique integer ID
- `text` — task description
- `status` — `pending` or `done`
- `priority` — `high`, `medium`, `low`, or `none`
- `due` — ISO date string (`YYYY-MM-DD`) or `null`
- `created` — date the task was created
- `completed` — date the task was marked done (if applicable)

---

Part of [Manzi's 100 GitHub Projects Roadmap](https://github.com/manzi)
