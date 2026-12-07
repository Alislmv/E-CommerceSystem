class Order:
    def __init__(self, name, orderID, date):
        self.name = name
        self.orderID = orderID
        self.date = date

    def __str__(self):
        return f"Order {self.orderID} - {self.name}"