from exceptions.customExceptions import (
    AuthorizationError,
    DuplicateEmailError,
    InvalidCredentialsError,
    UserNotFoundError,
    ValidationError,
)
from models.admin import Admin
from models.customer import Customer
from utils.helpers import createdAt, hashPassword, uniqueId
from utils.validators import (
    validateConfirmPassword,
    validateEmail,
    validateName,
    validatePassword,
)


def requireAdmin(actor):
    if actor is None or actor.role != "admin" or actor.isBlocked:
        raise AuthorizationError("This operation requires an active admin account")


def requireCustomer(actor):
    if actor is None or actor.role != "customer" or actor.isBlocked:
        raise AuthorizationError("This operation requires an active customer account")


class AuthService:
    def __init__(self, userRepository):
        self.userRepository = userRepository

    def register(self, name, surname, email, password, confirmPassword):
        name = validateName(name)
        surname = validateName(surname, "Surname")
        email = validateEmail(email)
        validatePassword(password)
        validateConfirmPassword(password, confirmPassword)
        if any(
            user.get("email", "") == email
            for user in self.userRepository.getAll()
        ):
            raise DuplicateEmailError(f"Email '{email}' is already registered")

        passwordHash, passwordSalt = hashPassword(password)
        customer = Customer(
            id=uniqueId(),
            name=name,
            surname=surname,
            email=email,
            passwordHash=passwordHash,
            passwordSalt=passwordSalt,
            role="customer",
            createdAt=createdAt(),
        )
        self.userRepository.add(customer.toDict())
        return customer

    def login(self, email, password):
        email = validateEmail(email)
        record = next(
            (
                user
                for user in self.userRepository.getAll()
                if user.get("email", "").casefold() == email
            ),
            None,
        )
        if record is None:
            raise InvalidCredentialsError("Email or password is incorrect")
        user = self._toUser(record)
        if user.isBlocked:
            raise InvalidCredentialsError("This account is blocked")
        if not user.verifyPassword(password):
            raise InvalidCredentialsError("Email or password is incorrect")
        return user

    def authenticate(self, email, password):
        try:
            self.login(email, password)
        except (InvalidCredentialsError, ValidationError):
            return False
        return True

    def createInitialAdmin(self, name, surname, email, password, confirmPassword):
        if any(
            user.get("role") == "admin"
            for user in self.userRepository.getAll()
        ):
            raise ValueError("An admin account already exists")

        return self._createAdmin(
            name,
            surname,
            email,
            password,
            confirmPassword,
        )

    def registerAdmin(self, name, surname, email, password, confirmPassword):
        return self._createAdmin(
            name,
            surname,
            email,
            password,
            confirmPassword,
        )

    def createAdmin(self, actor, name, surname, email, password, confirmPassword):
        requireAdmin(actor)
        return self._createAdmin(
            name,
            surname,
            email,
            password,
            confirmPassword,
        )

    def _createAdmin(self, name, surname, email, password, confirmPassword):
        name = validateName(name)
        surname = validateName(surname, "Surname")
        email = validateEmail(email)
        validatePassword(password)
        validateConfirmPassword(password, confirmPassword)
        if any(
            user.get("email", "").casefold() == email
            for user in self.userRepository.getAll()
        ):
            raise DuplicateEmailError(f"Email '{email}' is already registered")

        passwordHash, passwordSalt = hashPassword(password)
        admin = Admin(
            id=uniqueId(),
            name=name,
            surname=surname,
            email=email,
            passwordHash=passwordHash,
            passwordSalt=passwordSalt,
            role="admin",
            createdAt=createdAt(),
        )
        self.userRepository.add(admin.toDict())
        return admin

    def changePassword(self, actor, currentPassword, newPassword, confirmation):
        if actor.role == "admin":
            requireAdmin(actor)
        else:
            requireCustomer(actor)
        record = self.userRepository.getById(actor.id)
        if record is None:
            raise UserNotFoundError(f"User '{actor.id}' was not found")
        user = self._toUser(record)
        if not user.verifyPassword(currentPassword):
            raise InvalidCredentialsError("Current password is incorrect")
        validateConfirmPassword(newPassword, confirmation)
        user.setPassword(newPassword)
        self.userRepository.update(user.id, user.toDict())
        return user

    @staticmethod
    def _toUser(record):
        userType = Admin if record.get("role") == "admin" else Customer
        return userType(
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