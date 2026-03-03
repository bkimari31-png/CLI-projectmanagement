class User:
    _id_counter = 1

    def __init__(self, id, name, email, projects=None):
        self.id = id
        self.name = name
        self.email = email
        self.projects = projects or []

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            projects=data.get("projects", []),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "projects": self.projects,
        }

    def __str__(self):
        return f"{self.id}: {self.name} ({self.email})"
