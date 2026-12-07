# Todo CLI

> A polished command-line task manager with **priorities, due dates, ANSI colours**, and JSON storage.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)

---

## Features

- Add tasks with optional priority (`high` / `medium` / `low`) and due date
- Formatted table output with ANSI colour coding
- Filter by status, priority, or tasks due today
- Mark tasks as complete, edit text, delete individual tasks
- Bulk-clear all completed tasks
- Task statistics with ASCII progress bar
- Search tasks by keyword
- Persistent storage in `~/.todo_data.json`

---

## Install & Run

```bash
git clone https://github.com/Manzi-ol/todo-cli
cd todo-cli
# No pip install needed — standard library only
python todo.py --help
```

---

## Usage

```bash
python todo.py add "Buy groceries"
python todo.py add "Submit report" --priority high --due 2026-05-01

python todo.py list
python todo.py list --priority high
python todo.py list --due-today

python todo.py done 3
python todo.py edit 2 "Updated task text"
python todo.py delete 5
python todo.py clear-done
python todo.py stats
python todo.py search "groceries"
```

---

## Colour Coding

| Colour | Meaning |
|--------|---------|
| Green | Completed tasks |
| Red | Overdue tasks |
| Yellow | High priority |
| Cyan | Task IDs |

---

## Zero Dependencies

Python 3.10+ — standard library only. No pip install needed.

---

*Part of [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol) · Project #05*

## Install

```bash
pip install manzi-todo-cli
todo-cli --help
```

Prebuilt wheels and sdists are attached to every GitHub Release. `publish.yml` ships the package to PyPI via Trusted Publishing (no API token).
