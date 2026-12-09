from models.user import User


class Admin(User):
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
        if self.role != "admin":
            raise ValueError("Admin users must have the admin role")

    def getDashboard(self):
        return f"Admin dashboard: {self.getFullName()}"

    def addProduct(self, productService, name, description, price, stock, categoryId):
        return productService.addProduct(
            self,
            name,
            description,
            price,
            stock,
            categoryId,
        )

    def updateProduct(
        self,
        productService,
        productId,
        name,
        description,
        price,
        stock,
        categoryId,
    ):
        return productService.updateProduct(
            self,
            productId,
            name,
            description,
            price,
            stock,
            categoryId,
        )

    def deleteProduct(self, productService, productId):
        return productService.deleteProduct(self, productId)

    def manageOrders(self, orderService):
        return orderService.listAllOrders(self)

    def manageUsers(self, userService):
        return userService.listCustomers(self)

