from exceptions.customExceptions import (
    CategoryNotFoundError,
    DuplicateCategoryError,
    ValidationError,
)
from models.category import Category
from services.authService import requireAdmin
from utils.helpers import uniqueId
from utils.validators import validateDescription, validateName


class CategoryService:
    def __init__(self, categoryRepository, productRepository):
        self.categoryRepository = categoryRepository
        self.productRepository = productRepository

    def addCategory(self, actor, name, description):
        requireAdmin(actor)
        name = validateName(name, "Category name")
        description = validateDescription(description)
        if any(
            item["name"] == name
            for item in self.categoryRepository.getAll()
        ):
            raise DuplicateCategoryError(f"Category '{name}' already exists")

        category = Category(uniqueId(), name, description)
        self.categoryRepository.add(category.toDict())
        return category

    def listCategories(self, actor, includeInactive=False):
        if (
            actor is None
            or actor.isBlocked
            or actor.role not in {"admin", "customer"}
        ):
            requireAdmin(actor)
        if includeInactive:
            requireAdmin(actor)
        categories = [
            Category.fromDict(item)
            for item in self.categoryRepository.getAll()
        ]
        if not includeInactive:
            categories = [item for item in categories if item.isActive]
        return categories

    def getCategory(self, actor, categoryId):
        if (
            actor is None
            or actor.isBlocked
            or actor.role not in {"admin", "customer"}
        ):
            requireAdmin(actor)
        record = self.categoryRepository.getById(categoryId)
        if record is None or (
            actor.role == "customer" and not record.get("is_active", True)
        ):
            raise CategoryNotFoundError(f"Category '{categoryId}' was not found")
        return Category.fromDict(record)

    def searchCategories(self, actor, query):
        query = str(query).strip()
        return [
            category
            for category in self.listCategories(actor)
            if query in category.name
            or query in category.id
        ]

    def updateCategory(self, actor, categoryId, name, description):
        requireAdmin(actor)
        category = self._getCategory(categoryId)
        name = validateName(name, "Category name")
        description = validateDescription(description)
        for item in self.categoryRepository.getAll():
            if (
                str(item["id"]) != str(categoryId)
                and item["name"] == name
            ):
                raise DuplicateCategoryError(f"Category '{name}' already exists")
        category.update(name, description)
        self.categoryRepository.update(category.id, category.toDict())
        return category

    def deleteCategory(self, actor, categoryId):
        requireAdmin(actor)
        category = self._getCategory(categoryId)
        hasProducts = any(
            str(item.get("category_id")) == str(categoryId)
            for item in self.productRepository.getAll()
        )
        if hasProducts:
            raise ValidationError(
                "Category contains products; deactivate or move them first"
            )
        category.isActive = False
        self.categoryRepository.update(category.id, category.toDict())
        return category

    def _getCategory(self, categoryId):
        record = self.categoryRepository.getById(categoryId)
        if record is None:
            raise CategoryNotFoundError(f"Category '{categoryId}' was not found")
        return Category.fromDict(record)