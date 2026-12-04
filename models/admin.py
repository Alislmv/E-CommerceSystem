from models.product import Product
from user import User

class Admin(User):
    def __init__(self, id, name, surname, email, password, role, createdAt):
        super().__init__(id, name, surname, email, password, role, createdAt)

        self.products = []


    def addProduct(self, name, description, price, productID):
        for p in self.products:
            if p.productID == productID:
                print("Product with this ID already exists")
                return

        newProduct = Product(name, description, price, productID)
        self.products.append(newProduct)
        print("Product added successfully")


    def updateProduct(self, name, description, price, productID):
        for p in self.products:
            if p.productID == productID:
                p.updateProduct(name, description, price)
                print("Product updated successfully")
                return


    def deleteProduct(self, productID):
        for p in self.products:
            if p.productID == productID:
                self.products.remove(p)
                print("Product deleted successfully")
                return

    def manageOrders(self, orders):
        if not orders:
            print("No orders found")
            return

        for order in orders:
            print(order)
        


    def manageUsers(self, users):
        if not users:
            print("No users found")
            return

        for user in users:
            print(user)
        