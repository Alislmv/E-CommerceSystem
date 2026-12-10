from exceptions.customExceptions import InsufficientStockError, ValidationError


def validateNotEmpty(value, fieldName):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{fieldName} cannot be empty")
    return value.strip()


def validateName(value, fieldName="Name"):
    return validateNotEmpty(value, fieldName)


def validateEmail(email):
    email = validateNotEmpty(email, "Email").lower()
    if not email.endswith("@gmail.com"):
        raise ValidationError("Email must end with @gmail.com")
    return email


def validatePassword(password):
    if len(password) < 8:
        raise ValidationError("Password must contain at least 8 characters")
    return password


def validateConfirmPassword(password, confirmation):
    if password != confirmation:
        raise ValidationError("Passwords do not match")
    return confirmation


def validateProductName(name):
    name = validateNotEmpty(name, "Product name")
    if len(name) < 2:
        raise ValidationError("Product name must contain at least 2 characters")
    return name


def validatePrice(price):
    if price < 0:
        raise ValidationError("Price must be a number greater than zero")
    return float(price)


def validateStock(stock):
    if stock < 0:
        raise ValidationError("Stock must be a number greater than zero")
    return stock


def validateDescription(description):
    return validateNotEmpty(description, "Description")


def validateQuantity(quantity):
    if quantity < 1:
        raise ValidationError("Quantity must be a positive integer")
    return quantity


def validateStockAvailability(quantity, stock):
    validateQuantity(quantity)
    if quantity > stock:
        raise InsufficientStockError("Requested quantity exceeds available stock")


def validateOrderStatus(status):
    allowed = {"Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"}
    if status not in allowed:
        raise ValidationError("Invalid order status")
    return status


def validateShippingAddress(address):
    return validateNotEmpty(address, "Shipping address")


def validateId(value, fieldName="ID"):
    return validateNotEmpty(str(value) if value is not None else "", fieldName)


def validatePositiveNumber(value, fieldName="Value"):
    if (
        value is True
        or value is False
        or (not isinstance(value, int) and not isinstance(value, float))
        or value <= 0
    ):
        raise ValidationError(f"{fieldName} must be a positive number")
    return value


def validateNonNegativeNumber(value, fieldName="Value"):
    if (
        value is True
        or value is False
        or (not isinstance(value, int) and not isinstance(value, float))
        or value < 0
    ):
        raise ValidationError(f"{fieldName} must be a non-negative number")
    return float(value)
