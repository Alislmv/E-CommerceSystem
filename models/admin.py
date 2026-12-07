from models.product import Product
from user import User
from product import *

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


    def updateProduct(self, productId, newName):
        for p in self.products:
            if p.id == productId:
                p.name = newName
                return p
        print("Product not found")

    def deleteProduct(self, product):
        if product in self.products:
            self.products.remove(product)
        else:
            print("Product not found")


    def manageOrders(self, orders):
        for o in orders:
            print(o)


    def manageUsers(self, users):
        for u in users:
            print(u)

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
        
