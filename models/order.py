from exceptions.customExceptions import InvalidOrderStatusError
from models.orderItem import OrderItem
from utils.helpers import createdAt


class Order:
    validTransitions = {
        "Pending": {"Confirmed", "Cancelled"},
        "Confirmed": {"Processing", "Cancelled"},
        "Processing": {"Shipped"},
        "Shipped": {"Delivered"},
        "Delivered": set(),
        "Cancelled": set(),
    }

    def __init__(
        self,
        id,
        customerId,
        customerName,
        items,
        shippingAddress,
        orderDate=None,
        status="Pending",
    ):
        self.id = str(id)
        self.customerId = str(customerId)
        self.customerName = customerName
        self.items = list(items)
        self.shippingAddress = shippingAddress
        self.orderDate = orderDate or createdAt()
        self.status = status

    @property
    def totalPrice(self):
        return sum(item.subtotal for item in self.items)

    def updateStatus(self, newStatus):
        if newStatus not in self.validTransitions.get(self.status, set()):
            raise InvalidOrderStatusError(
                f"Cannot change order status from {self.status} to {newStatus}"
            )
        self.status = newStatus

    def toDict(self):
        return {
            "id": self.id,
            "customer_id": self.customerId,
            "customer_name": self.customerName,
            "items": [item.toDict() for item in self.items],
            "total_price": self.totalPrice,
            "order_date": self.orderDate,
            "status": self.status,
            "shipping_address": self.shippingAddress,
        }

    @property
    def orderId(self):
        return self.id

    @property
    def name(self):
        return self.customerName

    @property
    def date(self):
        return self.orderDate

    def getOrderInfo(self):
        return (
            f"Order ID: {self.id}\n"
            f"Customer: {self.customerName}\n"
            f"Date: {self.orderDate}\n"
            f"Status: {self.status}\n"
            f"Total: {round(self.totalPrice, 2)}"
        )

    @classmethod
    def fromDict(cls, data):
        return cls(
            id=data["id"],
            customerId=data["customer_id"],
            customerName=data["customer_name"],
            items=[OrderItem.fromDict(item) for item in data.get("items", [])],
            shippingAddress=data["shipping_address"],
            orderDate=data.get("order_date"),
            status=data.get("status", "Pending"),
        )

    def __str__(self):
        return f"Order {self.id} - {self.status} - ${round(self.totalPrice, 2)}"