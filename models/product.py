from utils.helpers import createdAt
from utils.validators import (
    validateDescription,
    validatePrice,
    validateProductName,
    validateStock,
)


class Product:
    def __init__(
        self,
        id,
        name,
        description,
        price,
        stock,
        categoryId,
        createdAtValue=None,
        updatedAtValue=None,
        isActive=True,
    ):
        self.id = str(id)
        self.name = validateProductName(name)
        self.description = validateDescription(description)
        self.price = price
        self.stock = stock
        self.categoryId = str(categoryId)
        self.createdAt = createdAtValue or createdAt()
        self.updatedAt = updatedAtValue or self.createdAt
        self.isActive = bool(isActive)

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = validatePrice(value)

    @property
    def stock(self):
        return self._stock

    @stock.setter
    def stock(self, value):
        self._stock = validateStock(value)

    def update(self, name, description, price, stock, categoryId):
        self.name = validateProductName(name)
        self.description = validateDescription(description)
        self.price = price
        self.stock = stock
        self.categoryId = str(categoryId)
        self.updatedAt = createdAt()

    def adjustStock(self, quantity):
        self.stock = validateStock(self.stock + quantity)
        self.updatedAt = createdAt()

    def toDict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "stock": self.stock,
            "category_id": self.categoryId,
            "created_at": self.createdAt,
            "updated_at": self.updatedAt,
            "is_active": self.isActive,
        }

    @property
    def productId(self):
        return self.id

    def updateProduct(self, name, description, price, stock=None, categoryId=None):
        self.update(
            name,
            description,
            price,
            self.stock if stock is None else stock,
            self.categoryId if categoryId is None else categoryId,
        )

    @classmethod
    def fromDict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            price=data["price"],
            stock=data["stock"],
            categoryId=data["category_id"],
            createdAtValue=data.get("created_at"),
            updatedAtValue=data.get("updated_at"),
            isActive=data.get("is_active", True),
        )

    def __str__(self):
        return f"{self.name} | ${self.price:.2f} | stock: {self.stock}"