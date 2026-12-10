from models.cart import Cart
from models.user import User


class Customer(User):
    def __init__(
        self,
        id,
        name,
        surname,
        email,
        passwordHash,
        passwordSalt,
        role,
        createdAt,
        isBlocked=False,
        cart=None,
    ):
        super().__init__(
            id,
            name,
            surname,
            email,
            passwordHash,
            passwordSalt,
            role,
            createdAt,
            isBlocked,
        )
        if self.role != "customer":
            raise ValueError("Customer users must have the customer role")
        self.cart = cart if cart is not None else Cart(self.id)

    def getDashboard(self):
        return f"Customer dashboard: {self.getFullName()}"

    def viewProducts(self, productService):
        return productService.listProducts(self)

    def searchProducts(self, productService, query):
        return productService.searchProducts(self, query)

    def addToCartThroughService(self, cartService, productId, quantity):
        return cartService.addToCart(self, productId, quantity)

    def removeFromCartThroughService(self, cartService, productId):
        return cartService.removeFromCart(self, productId)

    def checkout(self, orderService, shippingAddress):
        return orderService.checkout(self, shippingAddress)

    def addToCart(self, product):
        return self.cart.addItem(product, 1)

    def removeFromCart(self, product):
        try:
            productId = product.id
        except AttributeError:
            try:
                productId = product.productId
            except AttributeError:
                productId = product
        return self.cart.removeItem(productId)

    def checkout(self, orderService, shippingAddress):
        return orderService.checkout(self, shippingAddress)

    def viewOrders(self, orderService):
        return orderService.listMyOrders(self)
