from user import User

class Customer(User):
    def __init__(self, id, name, surname, email, password, role, createdAt):
        super().__init__(id, name, surname, email, password, role, createdAt)


        self.products = []


    def viewProducts(self):
        if not self.products:
            print("No product yet")
            return

        for p in self.products:
            print(p)



    def searchProduct(self, productID):
        for p in self.products:
            if p.productID == productID:
                return p

            return None


    def addToCart(self, cart):
        pass


    def removeFromCart():
        pass


    def checkout():
        pass


    def viewOrders():
        pass