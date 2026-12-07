class OrderService:
    def __init__(self):
        self.orders = []

    def addOrder(self, order):
        self.orders.append(order)

    def removeOrder(self, order):
        self.orders.remove(order)

    def getOrder(self, order):
        return next((o for o in self.orders if o == order), None)

    def addItem(self, item):
        if item not in self.items:
            self.items.append(item)
            return True
        return False

    def removeItem(self, item):
        if item in self.items:
            self.items.remove(item)
            return True
        return False

    def calculateTotal(self):
        total = 0
        for item in self.items:
            price = getattr(item, "price", 0)
            quantity = getattr(item, "quantity", 1)
            total += price * quantity
        return total

    def updateStatus(self, status):
        self.status = status

    def getOrderInfo(self):
        return (
            f"Order ID: {self.orderID}\n"
            f"Name: {self.name}\n"
            f"Date: {self.date}\n"
            f"Status: {self.status}\n"
            f"Total: {self.calculateTotal():.2f}"
        )

    def toDict(self):
        return {
            "name": self.name,
            "orderID": self.orderID,
            "date": self.date,
            "status": self.status,
            "items": [
                item.toDict() if hasattr(item, "toDict") else item.__dict__
                for item in self.items
            ],
            "total": self.calculateTotal(),
        }

    def __str__(self):
        return f"Order {self.orderID} - {self.status} - {self.name}"