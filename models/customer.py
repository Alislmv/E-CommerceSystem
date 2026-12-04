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


    def addToCart(self, product):
        self.cart.append(product)


    def removeFromCart(self, product):
        self.cart.remove(product)


    def checkout(self, cart):
        if not cart:
            print("Cart is empty")
            return

        total = 0
        for p in cart:
            total += p.price

        print(f"Total amount: {total}")
        print("Checkout successful")
        

    def viewOrders(self, orders):
        if not orders:
            print("No orders found")
            return

        for order in orders:
            print(order)