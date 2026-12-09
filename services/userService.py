from exceptions.customExceptions import DuplicateEmailError, UserNotFoundError
from models.customer import Customer
from services.authService import requireAdmin, requireCustomer
from utils.validators import validateEmail, validateName


class UserService:
    def __init__(self, userRepository, orderRepository):
        self.userRepository = userRepository
        self.orderRepository = orderRepository

    def listCustomers(self, actor):
        requireAdmin(actor)
        return [
            self._toCustomer(item)
            for item in self.userRepository.getAll()
            if item.get("role") == "customer"
        ]

    def getCustomer(self, actor, customerId):
        requireAdmin(actor)
        record = self.userRepository.getById(customerId)
        if record is None or record.get("role") != "customer":
            raise UserNotFoundError(f"Customer '{customerId}' was not found")
        return self._toCustomer(record)

    def searchCustomerByEmail(self, actor, email):
        requireAdmin(actor)
        email = email.strip()
        record = next(
            (
                item
                for item in self.userRepository.getAll()
                if item.get("role") == "customer"
                and item.get("email", "") == email
            ),
            None,
        )
        if record is None:
            raise UserNotFoundError(f"Customer '{email}' was not found")
        return self._toCustomer(record)

    def blockCustomer(self, actor, customerId):
        requireAdmin(actor)
        customer = self.getCustomer(actor, customerId)
        customer.isBlocked = True
        self.userRepository.update(customer.id, customer.toDict())
        return customer

    def unblockCustomer(self, actor, customerId):
        requireAdmin(actor)
        customer = self.getCustomer(actor, customerId)
        customer.isBlocked = False
        self.userRepository.update(customer.id, customer.toDict())
        return customer

    def getCustomerOrders(self, actor, customerId):
        requireAdmin(actor)
        customerRecord = self.userRepository.getById(customerId)
        if customerRecord is None or customerRecord.get("role") != "customer":
            raise UserNotFoundError(f"Customer '{customerId}' was not found")
        return [
            item
            for item in self.orderRepository.getAll()
            if str(item.get("customer_id")) == str(customerId)
        ]

    def updateProfile(self, customer, name=None, surname=None):
        requireCustomer(customer)
        record = self.userRepository.getById(customer.id)
        if record is None or record.get("role") != "customer":
            raise UserNotFoundError(f"Customer '{customer.id}' was not found")
        if name is not None:
            customer.name = validateName(name)
        if surname is not None:
            customer.surname = validateName(surname, "Surname")
        updated = self.userRepository.update(customer.id, customer.toDict())
        if updated is None:
            raise UserNotFoundError(f"Customer '{customer.id}' was not found")
        return customer

    def updateAdminProfile(self, admin, name, surname, email):
        requireAdmin(admin)
        record = self.userRepository.getById(admin.id)
        if record is None or record.get("role") != "admin":
            raise UserNotFoundError(f"Admin '{admin.id}' was not found")

        name = validateName(name)
        surname = validateName(surname, "Surname")
        email = validateEmail(email)
        if any(
            str(user.get("id")) != str(admin.id)
            and user.get("email", "").casefold() == email
            for user in self.userRepository.getAll()
        ):
            raise DuplicateEmailError(f"Email '{email}' is already registered")

        admin.name = name
        admin.surname = surname
        admin.email = email
        updated = self.userRepository.update(admin.id, admin.toDict())
        if updated is None:
            raise UserNotFoundError(f"Admin '{admin.id}' was not found")
        return admin

    @staticmethod
    def _toCustomer(record):
        return Customer(
            id=record["id"],
            name=record["name"],
            surname=record["surname"],
            email=record["email"],
            passwordHash=record["password_hash"],
            passwordSalt=record["password_salt"],
            role=record["role"],
            createdAt=record["created_at"],
            isBlocked=record.get("is_blocked", False),
        )