class Project:
    def __init__(self, id, title, description, due_date, owner_id, tasks=None):
        self.id = id
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner_id = owner_id
        self.tasks = tasks or []

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            owner_id=data["owner_id"],
            tasks=data.get("tasks", []),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_id": self.owner_id,
            "tasks": self.tasks,
        }

    def __str__(self):
        return f"{self.id}: {self.title} (Owner: {self.owner_id}, Due: {self.due_date})"
