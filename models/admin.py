from user import User
from product import *

class Admin(User):
    def __init__(self, id, name, surname, email, password, role, createdAt):
        super().__init__(id, name, surname, email, password, role, createdAt)

        self.products = []


    def addProduct(self, product):
        if product not in self.products:
            self.products.append(product)
            print("Product added successfully")

        else:
            print("This product is already exsists")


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