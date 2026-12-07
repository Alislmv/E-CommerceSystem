class ValidationError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(f"{self.__class__.__name__}: {message}")

class NameSurnameValidationError(ValidationError):
    @classmethod
    def check(cls, name, surname):
        if not name.strip() or not surname.strip():
            raise cls("Name and surname cannot be empty")
        if name.isdigit() or surname.isdigit():
            raise cls("Name and surname cannot contain only digits")

class PasswordValidationError(ValidationError):
    @classmethod
    def check(cls, password):
        if len(password) < 8:
            raise cls("Password must be at least 8 characters long")

class EmailValidationError(ValidationError):
    @classmethod
    def check(cls, email):
        if len(email.strip()) == 0:
            raise cls("Email cannot be empty")
        if "@" not in email or "." not in email:
            raise cls("Invalid email format")
        if email.count("@gmail.com") != 1 or not email.endswith("@gmail.com"):
            raise cls("Please enter a valid Gmail address")

class RoleValidationError(ValidationError):
    @classmethod
    def check(cls, role):
        if role not in ["admin", "user"]:
            raise cls("Role must be either admin or user")

class ProductValidationError(ValidationError):
    @classmethod
    def check(cls, name, description, price):
        if not name.strip():
            raise cls("Product name cannot be empty")
        if not description.strip():
            raise cls("Product description cannot be empty")
        if price < 0:
            raise cls("Product price cannot be negative")