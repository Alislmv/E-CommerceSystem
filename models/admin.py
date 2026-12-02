from user import User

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


    def updateProduct(self, productID):
        pass


    def deleteProduct(self, productID):
        pass


    def manageOrders():
        pass


    def manageUsers():
        pass