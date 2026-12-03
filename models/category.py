class Category:
    def __init__(self, id, name, description, isActive=True):
        self.id = id
        self.name = name
        self.description = description
        self.is_active = isActive

    def getCategoryInfo(self):
        return f"ID: {self.id}\nName: {self.name}\nDescription: {self.description}\n"

    def __str__(self):
        return f"{self.name} {self.description}"

    def updateCategory(self, name, description):
        if name != self.name:
            self.name = name
        else:
            print("New name cannot be same with old name")

        if description != self.description:
            self.description = description
        else:
            print("New description cannot be same with old description")
