class OrderItem:
    def __init__(self, productId, name, unitPrice, quantity):
        self.productId = str(productId)
        self.name = name
        self.unitPrice = float(unitPrice)
        self.quantity = int(quantity)

    @property
    def subtotal(self):
        return self.unitPrice * self.quantity

    @property
    def price(self):
        return self.unitPrice

    @property
    def productID(self):
        return self.productId

    def toDict(self):
        return {
            "product_id": self.productId,
            "name": self.name,
            "unit_price": self.unitPrice,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            productId=data["product_id"],
            name=data["name"],
            unitPrice=data["unit_price"],
            quantity=data["quantity"],
        )

    def __str__(self):
        return f"{self.quantity} x {self.name} @ ${round(self.unitPrice, 2)} each"
    
