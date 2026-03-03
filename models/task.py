class Task:
    def __init__(self, id, title, project_id, assignee_ids=None, completed=False):
        self.id = id
        self.title = title
        self.project_id = project_id
        self.assignee_ids = assignee_ids or []
        self.completed = completed

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=data["id"],
            title=data["title"],
            project_id=data["project_id"],
            assignee_ids=data.get("assignee_ids", []),
            completed=data.get("completed", False),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "project_id": self.project_id,
            "assignee_ids": self.assignee_ids,
            "completed": self.completed,
        }

    def __str__(self):
        status = "✔ Done" if self.completed else "⏳ Pending"
        return (
            f"{self.id}: {self.title} [{status}] "
            f"(Project: {self.project_id}, Assignees: {self.assignee_ids})"
        )
