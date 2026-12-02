from user import User

class Admin(User):
    def __init__(self, id, name, surname, email, password, role, createdAt):
        super().__init__(id, name, surname, email, password, role, createdAt)



    def addProduct(self, productID):
        pass


    def updateProduct(self, productID):
        pass


    def deleteProduct(self, productID):
        pass


    def manageOrders():
        pass


    def manageUsers():
        pass