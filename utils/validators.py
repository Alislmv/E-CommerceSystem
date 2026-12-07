from exceptions.customExceptions import *

def getNameSurname():
    try:
        name = input("Enter your name: ")
        surname = input("Enter your surname: ")
        NameSurnameValidationError.check(name, surname)
        return name, surname
    except NameSurnameValidationError as e:
        print(e)
        return None, None

def getPassword():
    try:
        password = input("Enter your password: ")
        PasswordValidationError.check(password)
        return password
    except PasswordValidationError as e:
        print(e)
        return None

def getEmail():
    try:
        email = input("Enter your email: ")
        EmailValidationError.check(email)
        return email
    except EmailValidationError as e:
        print(e)
        return None

def getRole():
    try:
        role = input("Enter your role (admin/user): ")
        RoleValidationError.check(role)
        return role
    except RoleValidationError as e:
        print(e)
        return None

def getProductData():
    try:
        name = input("Enter product name: ")
        description = input("Enter product description: ")
        price = float(input("Enter product price: "))
        ProductValidationError.check(name, description, price)
        return name, description, price
    except ProductValidationError as e:
        print(e)
        return None, None, None

def getPrice():
    try:
        price = float(input("Enter product price: "))
        if price < 0:
            raise ValueError("Price cannot be negative")
        return price
    except ValueError as e:
        print(e)
        return None

def GetInt():
    while True:
        try:
            value = int(input("Enter an integer: "))
            return value
        except ValueError:
            print("Invalid input. Please enter a valid integer.")

def GetFloat():
    while True:
        try:
            value = float(input("Enter a float: "))
            return value
        except ValueError:
            print("Invalid input. Please enter a valid float.")
