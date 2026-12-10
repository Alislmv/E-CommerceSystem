from exceptions.customExceptions import (
    InsufficientStockError,
    ProductNotFoundError,
    ValidationError,
)
from models.cart import Cart
from models.product import Product
from services.authService import requireCustomer
from utils.validators import validateQuantity


class CartService:
    def __init__(self, cartRepository, productRepository):
        self.cartRepository = cartRepository
        self.productRepository = productRepository

    def getCart(self, customer):
        requireCustomer(customer)
        record = self.cartRepository.getById(customer.id)
        cart = Cart.fromDict(record) if record is not None else Cart(customer.id)
        customer.cart = cart
        return cart

    def addToCart(self, customer, productId, quantity):
        requireCustomer(customer)
        validateQuantity(quantity)
        record = self.productRepository.getById(productId)
        if record is None or not record.get("is_active", True):
            raise ProductNotFoundError(f"Active product '{productId}' was not found")
        if record["stock"] < 1:
            raise InsufficientStockError("Product is out of stock")

        cart = self.getCart(customer)
        item = cart.addItem(_productFromRecord(record), quantity)
        if item.quantity > record["stock"]:
            raise InsufficientStockError("Cart quantity exceeds available stock")
        self._saveCart(cart)
        return cart

    def updateQuantity(self, customer, productId, quantity):
        requireCustomer(customer)
        if (
            quantity is True
            or quantity is False
            or not isinstance(quantity, int)
            or quantity < 0
        ):
            raise ValidationError("Quantity must be a non-negative integer")
        cart = self.getCart(customer)
        item = next(
            (item for item in cart.items if item.productId == str(productId)),
            None,
        )
        if item is None:
            raise ProductNotFoundError("Product is not in this cart")
        if quantity == 0:
            cart.removeItem(productId)
        else:
            record = self.productRepository.getById(productId)
            if record is None or not record.get("is_active", True):
                raise ProductNotFoundError(f"Active product '{productId}' was not found")
            if quantity > record["stock"]:
                raise InsufficientStockError("Cart quantity exceeds available stock")
            item.quantity = quantity
        self._saveCart(cart)
        return cart

    def removeFromCart(self, customer, productId):
        requireCustomer(customer)
        cart = self.getCart(customer)
        if not cart.removeItem(productId):
            raise ProductNotFoundError("Product is not in this cart")
        self._saveCart(cart)
        return cart

    def clearCart(self, customer):
        requireCustomer(customer)
        cart = self.getCart(customer)
        cart.clear()
        self._saveCart(cart)
        return cart

    def _saveCart(self, cart):
        data = cart.toDict()
        if self.cartRepository.getById(cart.customerId) is None:
            self.cartRepository.add(data)
        else:
            self.cartRepository.update(cart.customerId, data)


def _productFromRecord(record):
    return Product.fromDict(record)