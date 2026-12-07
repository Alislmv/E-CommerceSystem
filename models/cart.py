from dataclasses import dataclass

@dataclass
class CartItem:
    productID: str
    name: str
    price: float
    quantity: int


class Cart:
    def addItem(self, product):
        if product not in self.items:
            self.item.append(product)