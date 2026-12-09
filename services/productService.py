from exceptions.customExceptions import CategoryNotFoundError, ProductNotFoundError
from models.product import Product
from utils.helpers import uniqueId
from utils.validators import validateDescription, validatePrice, validateProductName, validateStock
from services.authService import requireAdmin
from exceptions.customExceptions import ValidationError
from utils.validators import validateNonNegativeNumber


class ProductService:
    def __init__(self, productRepository, categoryRepository):
        self.productRepository = productRepository
        self.categoryRepository = categoryRepository

    def addProduct(self, actor, name, description, price, stock, categoryId):
        requireAdmin(actor)
        name = validateProductName(name)
        description = validateDescription(description)
        price = validatePrice(price)
        stock = validateStock(stock)
        category = self.categoryRepository.getById(categoryId)
        if category is None or not category.get("is_active", True):
            raise CategoryNotFoundError(f"Active category '{categoryId}' was not found")

        product = Product(
            id=uniqueId(),
            name=name,
            description=description,
            price=price,
            stock=stock,
            categoryId=categoryId,
        )
        self.productRepository.add(product.toDict())
        return product

    def listProducts(self, actor):
        if (
            actor is None
            or actor.isBlocked
            or actor.role not in {"admin", "customer"}
        ):
            requireAdmin(actor)
        records = self.productRepository.getAll()
        if actor.role == "admin":
            return [Product.fromDict(item) for item in records]
        return [
            Product.fromDict(item)
            for item in records
            if item.get("is_active", True)
        ]

    def getProduct(self, actor, productId):
        if (
            actor is None
            or actor.isBlocked
            or actor.role not in {"admin", "customer"}
        ):
            requireAdmin(actor)
        product = self._getProduct(productId)
        if actor.role == "customer" and not product.isActive:
            raise ProductNotFoundError(f"Active product '{productId}' was not found")
        return product

    def searchProducts(self, actor, query):
        query = str(query).strip()
        products = self.listProducts(actor)
        categories = {
            str(item["id"]): item["name"].casefold()
            for item in self.categoryRepository.getAll()
        }
        return [
            product
            for product in products
            if query in product.id.casefold()
            or query in product.name.casefold()
            or query in categories.get(product.categoryId, "")
        ]

    def filterProducts(
        self,
        actor,
        categoryId=None,
        minimumPrice=None,
        maximumPrice=None,
        availableOnly=False,
        sortBy=None,
    ):
        if minimumPrice is not None:
            minimumPrice = validateNonNegativeNumber(
                minimumPrice,
                "Minimum price",
            )
        if maximumPrice is not None:
            maximumPrice = validateNonNegativeNumber(
                maximumPrice,
                "Maximum price",
            )
        if (
            minimumPrice is not None
            and maximumPrice is not None
            and minimumPrice > maximumPrice
        ):
            raise ValidationError("Minimum price cannot exceed maximum price")

        products = self.listProducts(actor)
        if categoryId is not None:
            products = [
                product for product in products if product.categoryId == str(categoryId)
            ]
        if minimumPrice is not None:
            products = [item for item in products if item.price >= minimumPrice]
        if maximumPrice is not None:
            products = [item for item in products if item.price <= maximumPrice]
        if availableOnly:
            products = [item for item in products if item.stock > 0]
        if sortBy == "lowToHigh":
            products.sort(key=lambda item: item.price)
        elif sortBy == "highToLow":
            products.sort(key=lambda item: item.price, reverse=True)
        elif sortBy is not None:
            raise ValidationError("Invalid product sorting option")
        return products

    def updateProduct(
        self,
        actor,
        productId,
        name,
        description,
        price,
        stock,
        categoryId,
    ):
        requireAdmin(actor)
        product = self._getProduct(productId)
        name = validateProductName(name)
        description = validateDescription(description)
        price = validatePrice(price)
        stock = validateStock(stock)
        category = self.categoryRepository.getById(categoryId)
        if category is None or not category.get("is_active", True):
            raise CategoryNotFoundError(f"Active category '{categoryId}' was not found")
        product.update(name, description, price, stock, categoryId)
        self.productRepository.update(product.id, product.toDict())
        return product

    def deleteProduct(self, actor, productId):
        requireAdmin(actor)
        product = self._getProduct(productId)
        product.isActive = False
        self.productRepository.update(product.id, product.toDict())
        return product

    def _getProduct(self, productId):
        record = self.productRepository.getById(productId)
        if record is None:
            raise ProductNotFoundError(f"Product '{productId}' was not found")
        return Product.fromDict(record)