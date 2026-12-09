from exceptions.customExceptions import (
    EmptyCartError,
    InsufficientStockError,
    InvalidOrderStatusError,
    OrderNotFoundError,
    ProductNotFoundError,
)
from models.order import Order
from models.orderItem import OrderItem
from models.product import Product
from services.authService import requireAdmin, requireCustomer
from utils.helpers import uniqueId
from utils.validators import validateOrderStatus, validateShippingAddress


class OrderService:
    def __init__(self, orderRepository, productRepository, cartService):
        self.orderRepository = orderRepository
        self.productRepository = productRepository
        self.cartService = cartService

    def checkout(self, customer, shippingAddress):
        requireCustomer(customer)
        shippingAddress = validateShippingAddress(shippingAddress)
        cart = self.cartService.getCart(customer)
        if not cart.items:
            raise EmptyCartError("Cannot checkout an empty cart")

        products = []
        orderItems = []
        for item in cart.items:
            record = self.productRepository.getById(item.productId)
            if record is None or not record.get("is_active", True):
                raise ProductNotFoundError(
                    f"Active product '{item.productId}' was not found"
                )
            product = Product.fromDict(record)
            if product.stock < item.quantity:
                raise InsufficientStockError(
                    f"Not enough stock for {product.name}; available: {product.stock}"
                )
            products.append(product)
            orderItems.append(
                OrderItem(
                    productId=product.id,
                    name=product.name,
                    unitPrice=product.price,
                    quantity=item.quantity,
                )
            )

        order = Order(
            id=uniqueId(),
            customerId=customer.id,
            customerName=customer.getFullName(),
            items=orderItems,
            shippingAddress=shippingAddress,
        )

        for product, item in zip(products, cart.items):
            product.adjustStock(-item.quantity)
            self.productRepository.update(product.id, product.toDict())
        self.orderRepository.add(order.toDict())
        self.cartService.clearCart(customer)
        return order

    def listMyOrders(self, customer):
        requireCustomer(customer)
        return [
            Order.fromDict(item)
            for item in self.orderRepository.getAll()
            if str(item.get("customer_id")) == customer.id
        ]

    def getMyOrder(self, customer, orderId):
        requireCustomer(customer)
        order = self._getOrder(orderId)
        if order.customerId != customer.id:
            raise OrderNotFoundError(f"Order '{orderId}' was not found")
        return order

    def searchMyOrders(self, customer, orderId=None, status=None):
        orders = self.listMyOrders(customer)
        if orderId is not None:
            orders = [order for order in orders if order.id == str(orderId)]
        if status is not None:
            validateOrderStatus(status)
            orders = [order for order in orders if order.status == status]
        return orders

    def cancelMyOrder(self, customer, orderId):
        requireCustomer(customer)
        order = self.getMyOrder(customer, orderId)
        if order.status not in {"Pending", "Confirmed"}:
            raise InvalidOrderStatusError(
                "Only Pending or Confirmed orders can be cancelled by customers"
            )
        self._cancelOrder(order)
        return order

    def listAllOrders(self, actor):
        requireAdmin(actor)
        return [Order.fromDict(item) for item in self.orderRepository.getAll()]

    def searchOrder(self, actor, orderId):
        requireAdmin(actor)
        return self._getOrder(orderId)

    def filterOrdersByStatus(self, actor, status):
        requireAdmin(actor)
        validateOrderStatus(status)
        return [
            order
            for order in self.listAllOrders(actor)
            if order.status == status
        ]

    def updateOrderStatus(self, actor, orderId, newStatus):
        requireAdmin(actor)
        validateOrderStatus(newStatus)
        order = self._getOrder(orderId)
        if newStatus == "Cancelled":
            self._cancelOrder(order)
            return order
        order.updateStatus(newStatus)
        self.orderRepository.update(order.id, order.toDict())
        return order

    def dashboardStatistics(self, actor, userRepository):
        requireAdmin(actor)
        products = self.productRepository.getAll()
        orders = self.listAllOrders(actor)
        customers = [
            user
            for user in userRepository.getAll()
            if user.get("role") == "customer"
        ]
        return {
            "totalProducts": len(products),
            "activeProducts": sum(
                1 for product in products if product.get("is_active", True)
            ),
            "totalCustomers": len(customers),
            "totalOrders": len(orders),
            "pendingOrders": sum(1 for order in orders if order.status == "Pending"),
            "deliveredOrders": sum(1 for order in orders if order.status == "Delivered"),
            "cancelledOrders": sum(1 for order in orders if order.status == "Cancelled"),
            "totalRevenue": sum(
                order.totalPrice for order in orders if order.status == "Delivered"
            ),
        }

    def _getOrder(self, orderId):
        record = self.orderRepository.getById(orderId)
        if record is None:
            raise OrderNotFoundError(f"Order '{orderId}' was not found")
        return Order.fromDict(record)

    def _cancelOrder(self, order):
        if order.status not in {"Pending", "Confirmed"}:
            raise InvalidOrderStatusError(
                f"Order in {order.status} status cannot be cancelled"
            )
        products = []
        for item in order.items:
            record = self.productRepository.getById(item.productId)
            if record is None:
                raise ProductNotFoundError(
                    f"Product '{item.productId}' for this order was not found"
                )
            product = Product.fromDict(record)
            product.adjustStock(item.quantity)
            products.append(product)

        order.updateStatus("Cancelled")
        self.orderRepository.update(order.id, order.toDict())
        for product in products:
            self.productRepository.update(product.id, product.toDict())