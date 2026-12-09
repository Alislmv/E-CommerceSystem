from utils.helpers import createdAt
from utils.validators import validateDescription, validateName


class Category:
    def __init__(self, id, name, description, isActive=True, updatedAt=None):
        self.id = str(id)
        self.name = validateName(name, "Category name")
        self.description = validateDescription(description)
        self.isActive = bool(isActive)
        self.updatedAt = updatedAt or createdAt()

    def update(self, name, description):
        self.name = validateName(name, "Category name")
        self.description = validateDescription(description)
        self.updatedAt = createdAt()

    def toDict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_active": self.isActive,
            "updated_at": self.updatedAt,
        }

    def getCategoryInfo(self):
        return (
            f"ID: {self.id}\nName: {self.name}\n"
            f"Description: {self.description}\nIs Active: {self.isActive}"
        )

    def updateCategory(self, name, description):
        self.update(name, description)

    @classmethod
    def fromDict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            isActive=data.get("is_active", True),
            updatedAt=data.get("updated_at"),
        )

    def __str__(self):
        return f"{self.name} ({self.id})"
