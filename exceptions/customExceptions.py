class ECommerceError(Exception):
    """Base class for expected application errors."""


class ValidationError(ECommerceError, ValueError):
    def __init__(self, message):
        self.message = message
        super().__init__(message)


class AuthorizationError(ECommerceError):
    pass


class PersistenceError(ECommerceError):
    pass


class InvalidCredentialsError(ECommerceError):
    pass


class UserNotFoundError(ECommerceError):
    pass


class ProductNotFoundError(ECommerceError):
    pass


class CategoryNotFoundError(ECommerceError):
    pass


class OrderNotFoundError(ECommerceError):
    pass


class EmptyCartError(ValidationError):
    pass


class InsufficientStockError(ValidationError):
    pass


class DuplicateEmailError(ValidationError):
    pass


class DuplicateCategoryError(ValidationError):
    pass


class InvalidOrderStatusError(ValidationError):
    pass


class NameSurnameValidationError(ValidationError):
    @classmethod
    def check(cls, name, surname):
        from utils.validators import validateName

        try:
            validateName(name)
            validateName(surname, "Surname")
        except ValidationError as e:
            raise cls(str(e)) from e


class PasswordValidationError(ValidationError):
    @classmethod
    def check(cls, password):
        from utils.validators import validatePassword

        try:
            validatePassword(password)
        except ValidationError as e:
            raise cls(str(e)) from e


class EmailValidationError(ValidationError):
    @classmethod
    def check(cls, email):
        from utils.validators import validateEmail

        try:
            validateEmail(email)
        except ValidationError as e:
            raise cls(str(e)) from e


class RoleValidationError(ValidationError):
    @classmethod
    def check(cls, role):
        if role not in {"admin", "customer"}:
            raise cls("Role must be either admin or customer")


class ProductValidationError(ValidationError):
    @classmethod
    def check(cls, name, description, price):
        from utils.validators import (
            validateDescription,
            validatePrice,
            validateProductName,
        )

        try:
            validateProductName(name)
            validateDescription(description)
            validatePrice(price)
        except ValidationError as e:
            raise cls(str(e)) from e


class PasswordConfirmationError(ValidationError):
    @classmethod
    def check(cls, password, confirmation):
        from utils.validators import validateConfirmPassword

        try:
            validateConfirmPassword(password, confirmation)
        except ValidationError as e:
            raise cls(str(e)) from e


PasswordMismatchError = PasswordConfirmationError
