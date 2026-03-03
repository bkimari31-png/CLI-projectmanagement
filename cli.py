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
    print(f"✅ User #{user.id} '{user.name}' added successfully!")


def cmd_list_users(_args):
    users = load_users()
    if not users:
        print("No users found.")
        return
    print("📋 Users:")
    for u in users:
        print(str(u))


# ----------------------------
# CLI Functions: Projects
# ----------------------------

def cmd_add_project(args):
    users = load_users()
    projects = load_projects()

    owner = next((u for u in users if u.id == args.user_id), None)
    if not owner:
        print(f"❌ User with id {args.user_id} not found.")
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
    print(f"✅ Project #{project.id} '{project.title}' created for user {owner.name}.")


def cmd_list_projects(_args):
    projects = load_projects()
    if not projects:
        print("No projects found.")
        return

    print("📂 Projects:")
    for p in projects:
        print(str(p))


def cmd_list_user_projects(args):
    users = load_users()
    projects = load_projects()

    user = next((u for u in users if u.id == args.user_id), None)
    if not user:
        print(f"❌ User with id {args.user_id} not found.")
        return

    user_projects = [p for p in projects if p.owner_id == user.id]
    if not user_projects:
        print(f"User {user.name} has no projects.")
        return

    print(f"📂 Projects for {user.name}:")
    for p in user_projects:
        print(str(p))


# ----------------------------
# CLI Functions: Tasks
# ----------------------------

def cmd_add_task(args):
    projects = load_projects()
    users = load_users()
    tasks = load_tasks()

    project = next((p for p in projects if p.id == args.project_id), None)
    if not project:
        print(f"❌ Project with id {args.project_id} not found.")
        return

    assignees = []
    if args.assignees:
        for uid in args.assignees:
            u = next((u for u in users if u.id == uid), None)
            if u:
                assignees.append(uid)
            else:
                print(f"⚠️ User id {uid} not found, skipping.")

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
    print(f"✅ Task #{task.id} '{task.title}' added to project {project.title}.")


def cmd_list_tasks(_args):
    tasks = load_tasks()
    if not tasks:
        print("No tasks found.")
        return

    print("✅ Tasks:")
    for t in tasks:
        print(str(t))


def cmd_complete_task(args):
    tasks = load_tasks()
    task = next((t for t in tasks if t.id == args.task_id), None)
    if not task:
        print(f"❌ Task with id {args.task_id} not found.")
        return

    task.completed = True
    save_tasks(tasks)
    print(f"✅ Task #{task.id} marked as complete.")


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
