from rich.console import Console
from rich.table import Table

console = Console()

import argparse
from models import User, Project, Task
from services import (
    load_users,
    save_users,
    load_projects,
    save_projects,
    load_tasks,
    save_tasks,
)
from services.storage import (
    get_next_user_id,
    get_next_project_id,
    get_next_task_id,
)

# ----------------------------
# CLI Functions: Users
# ----------------------------

def cmd_add_user(args):
    users = load_users()
    new_id = get_next_user_id()
    user = User(id=new_id, name=args.name, email=args.email)
    users.append(user)
    save_users(users)
    console.print(f"[green]✅ User #{user.id} '{user.name}' added successfully![/]")

def cmd_list_users(_args):
    users = load_users()
    if not users:
        console.print("[yellow]No users found.[/]")
        return

    table = Table(title="Users")
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Name", style="green")
    table.add_column("Email", style="magenta")

    for u in users:
        table.add_row(str(u.id), u.name, u.email)

    console.print(table)

# ----------------------------
# CLI Functions: Projects
# ----------------------------

def cmd_add_project(args):
    users = load_users()
    projects = load_projects()

    owner = next((u for u in users if u.id == args.user_id), None)
    if not owner:
        console.print(f"[red]❌ User with id {args.user_id} not found.[/]")
        return

    new_id = get_next_project_id()
    project = Project(
        id=new_id,
        title=args.title,
        description=args.description,
        due_date=args.due_date,
        owner_id=owner.id,
    )
    projects.append(project)
    owner.projects.append(project.id)

    save_projects(projects)
    save_users(users)
    console.print(
        f"[green]✅ Project #{project.id} '{project.title}' created for user {owner.name}.[/]"
    )

def cmd_list_projects(_args):
    projects = load_projects()
    if not projects:
        console.print("[yellow]No projects found.[/]")
        return

    table = Table(title="Projects")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Owner ID")
    table.add_column("Due Date")

    for p in projects:
        table.add_row(str(p.id), p.title, str(p.owner_id), p.due_date)

    console.print(table)

def cmd_list_user_projects(args):
    users = load_users()
    projects = load_projects()

    user = next((u for u in users if u.id == args.user_id), None)
    if not user:
        console.print(f"[red]❌ User with id {args.user_id} not found.[/]")
        return

    user_projects = [p for p in projects if p.owner_id == user.id]
    if not user_projects:
        console.print(f"[yellow]User {user.name} has no projects.[/]")
        return

    table = Table(title=f"Projects for {user.name}")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Due Date")

    for p in user_projects:
        table.add_row(str(p.id), p.title, p.due_date)

    console.print(table)

# ----------------------------
# CLI Functions: Tasks
# ----------------------------

def cmd_add_task(args):
    projects = load_projects()
    users = load_users()
    tasks = load_tasks()

    project = next((p for p in projects if p.id == args.project_id), None)
    if not project:
        console.print(f"[red]❌ Project with id {args.project_id} not found.[/]")
        return

    assignees = []
    if args.assignees:
        for uid in args.assignees:
            u = next((u for u in users if u.id == uid), None)
            if u:
                assignees.append(uid)
            else:
                console.print(f"[yellow]⚠️ User id {uid} not found, skipping.[/]")

    new_id = get_next_task_id()
    task = Task(
        id=new_id,
        title=args.title,
        project_id=project.id,
        assignee_ids=assignees,
        completed=False,
    )

    tasks.append(task)
    project.tasks.append(task.id)

    save_tasks(tasks)
    save_projects(projects)
    console.print(
        f"[green]✅ Task #{task.id} '{task.title}' added to project {project.title}.[/]"
    )

def cmd_list_tasks(_args):
    tasks = load_tasks()
    if not tasks:
        console.print("[yellow]No tasks found.[/]")
        return

    table = Table(title="Tasks")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Project ID")
    table.add_column("Assignees")
    table.add_column("Completed")

    for t in tasks:
        status = "✔ Done" if t.completed else "⏳ Pending"
        table.add_row(
            str(t.id),
            t.title,
            str(t.project_id),
            ", ".join(str(a) for a in t.assignee_ids),
            status,
        )

    console.print(table)

def cmd_complete_task(args):
    tasks = load_tasks()
    task = next((t for t in tasks if t.id == args.task_id), None)
    if not task:
        console.print(f"[red]❌ Task with id {args.task_id} not found.[/]")
        return

    task.completed = True
    save_tasks(tasks)
    console.print(f"[green]✅ Task #{task.id} marked as complete.[/]")

# ----------------------------
# Argument parser
# ----------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Project Management CLI")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.required = True

    # Users
    add_user_cmd = subparsers.add_parser("add-user", help="Add a new user")
    add_user_cmd.add_argument("--name", required=True, help="User's name")
    add_user_cmd.add_argument("--email", required=True, help="User's email")
    add_user_cmd.set_defaults(func=cmd_add_user)

    list_users_cmd = subparsers.add_parser("list-users", help="List all users")
    list_users_cmd.set_defaults(func=cmd_list_users)

    # Projects
    add_project_cmd = subparsers.add_parser("add-project", help="Add a project")
    add_project_cmd.add_argument("--user-id", type=int, required=True, help="Owner user id")
    add_project_cmd.add_argument("--title", required=True, help="Project title")
    add_project_cmd.add_argument("--description", default="", help="Project description")
    add_project_cmd.add_argument("--due-date", default="", help="Due date (string)")
    add_project_cmd.set_defaults(func=cmd_add_project)

    list_projects_cmd = subparsers.add_parser("list-projects", help="List all projects")
    list_projects_cmd.set_defaults(func=cmd_list_projects)

    lup_cmd = subparsers.add_parser("list-user-projects", help="List projects for a user")
    lup_cmd.add_argument("--user-id", type=int, required=True, help="User id")
    lup_cmd.set_defaults(func=cmd_list_user_projects)

    # Tasks
    add_task_cmd = subparsers.add_parser("add-task", help="Add a task to a project")
    add_task_cmd.add_argument("--project-id", type=int, required=True)
    add_task_cmd.add_argument("--title", required=True)
    add_task_cmd.add_argument(
        "--assignees",
        type=int,
        nargs="*",
        help="User IDs assigned to this task",
    )
    add_task_cmd.set_defaults(func=cmd_add_task)

    list_tasks_cmd = subparsers.add_parser("list-tasks", help="List all tasks")
    list_tasks_cmd.set_defaults(func=cmd_list_tasks)

    complete_task_cmd = subparsers.add_parser("complete-task", help="Mark task as complete")
    complete_task_cmd.add_argument("--task-id", type=int, required=True)
    complete_task_cmd.set_defaults(func=cmd_complete_task)

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
