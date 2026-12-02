from user import User

class Customer(User):
    def __init__(self, id, name, surname, email, password, role, createdAt):
        super().__init__(id, name, surname, email, password, role, createdAt)


    def viewProducts():
        pass


    def searchProduct():
        pass


    def addToCart():
        pass


    def removeFromCart():
        pass


    def checkout():
        pass


    def viewOrders():
        pass