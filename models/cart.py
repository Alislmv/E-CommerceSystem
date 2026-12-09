from dataclasses import dataclass


@dataclass
class CartItem:
    productId: str
    name: str
    unitPrice: float
    quantity: int

    @property
    def price(self):
        return self.unitPrice

    @property
    def subtotal(self):
        return self.unitPrice * self.quantity

    def toDict(self):
        return {
            "product_id": self.productId,
            "name": self.name,
            "unit_price": self.unitPrice,
            "quantity": self.quantity,
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            productId=str(data["product_id"]),
            name=data["name"],
            unitPrice=float(data["unit_price"]),
            quantity=int(data["quantity"]),
        )


class Cart:
    def __init__(self, customerId, items=None):
        self.customerId = str(customerId)
        self.items = list(items) if items is not None else []

    def addItem(self, product, quantity):
        for item in self.items:
            if item.productId == product.id:
                item.quantity += quantity
                return item
        item = CartItem(product.id, product.name, product.price, quantity)
        self.items.append(item)
        return item

    def updateQuantity(self, productId, quantity):
        item = next(
            (item for item in self.items if item.productId == str(productId)),
            None,
        )
        if item is None:
            return False
        if quantity == 0:
            self.items.remove(item)
        else:
            item.quantity = quantity
        return True

    def removeItem(self, productId):
        item = next(
            (item for item in self.items if item.productId == str(productId)),
            None,
        )
        if item is None:
            return False
        self.items.remove(item)
        return True

    def clear(self):
        self.items.clear()

    def calculateTotal(self):
        return sum(item.subtotal for item in self.items)

    def toDict(self):
        return {
            "customer_id": self.customerId,
            "items": [item.toDict() for item in self.items],
        }

    @classmethod
    def fromDict(cls, data):
        return cls(
            customerId=data["customer_id"],
            items=[CartItem.fromDict(item) for item in data.get("items", [])],
        )
