import json
import os
from pathlib import Path
from typing import List
from models import User, Project, Task

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATA_FILE = DATA_DIR / "storage.json"


def _default_data() -> dict:
    return {"users": [], "projects": [], "tasks": []}


def load_data() -> dict:
    if not DATA_FILE.exists():
        return _default_data()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            data.setdefault("users", [])
            data.setdefault("projects", [])
            data.setdefault("tasks", [])
            return data
    except json.JSONDecodeError:
        return _default_data()


def save_data(data: dict) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def load_users() -> List[User]:
    data = load_data()
    return [User.from_dict(u) for u in data["users"]]


def save_users(users: List[User]) -> None:
    data = load_data()
    data["users"] = [u.to_dict() for u in users]
    save_data(data)


def load_projects() -> List[Project]:
    data = load_data()
    return [Project.from_dict(p) for p in data["projects"]]


def save_projects(projects: List[Project]) -> None:
    data = load_data()
    data["projects"] = [p.to_dict() for p in projects]
    save_data(data)


def load_tasks() -> List[Task]:
    data = load_data()
    return [Task.from_dict(t) for t in data["tasks"]]


def save_tasks(tasks: List[Task]) -> None:
    data = load_data()
    data["tasks"] = [t.to_dict() for t in tasks]
    save_data(data)


def get_next_user_id() -> int:
    users = load_users()
    return max((u.id for u in users), default=0) + 1


def get_next_project_id() -> int:
    projects = load_projects()
    return max((p.id for p in projects), default=0) + 1


def get_next_task_id() -> int:
    tasks = load_tasks()
    return max((t.id for t in tasks), default=0) + 1
