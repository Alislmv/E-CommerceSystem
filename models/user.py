from exceptions.customExceptions import ValidationError
from utils.helpers import hashPassword, verifyPassword
from utils.validators import validateEmail, validateName, validatePassword

class User:
    def __init__(
        self,
        id,
        name,
        surname,
        email,
        passwordHash,
        passwordSalt,
        role,
        createdAt,
        isBlocked=False,
    ):
        self.id = id
        self.name = validateName(name)
        self.surname = validateName(surname, "Surname")
        self.email = validateEmail(email)
        self.__passwordHash = passwordHash
        self.__passwordSalt = passwordSalt
        self.role = role
        self.createdAt = createdAt
        self.isBlocked = bool(isBlocked)

    def getFullName(self):
        return f"{self.name} {self.surname}"

    def verifyPassword(self, password):
        return verifyPassword(password, self.__passwordHash, self.__passwordSalt)

    def setPassword(self, newPassword):
        validatePassword(newPassword)
        if self.verifyPassword(newPassword):
            raise ValidationError("New password must differ from the current password")
        self.__passwordHash, self.__passwordSalt = hashPassword(newPassword)

    def getProfileData(self):
        return {
            "id": self.id,
            "name": self.name,
            "surname": self.surname,
            "email": self.email,
            "role": self.role,
            "created_at": self.createdAt,
        }

    def getDashboard(self):
        return f"Welcome, {self.getFullName()}"

    def toDict(self):
        return {
            "id": self.id,
            "name": self.name,
            "surname": self.surname,
            "email": self.email,
            "password_hash": self.__passwordHash,
            "password_salt": self.__passwordSalt,
            "role": self.role,
            "created_at": self.createdAt,
            "is_blocked": self.isBlocked,
        }

    def getFullNameText(self):
        return f"Name: {self.name}\nSurname: {self.surname}"

    def changePassword(self, newPassword):
        try:
            self.setPassword(newPassword)
        except ValidationError as error:
            if "differ from the current password" in str(error):
                return False
            raise
        return True

    def getProfile(self):
        return (
            f"ID: {self.id}\nName: {self.name}\nSurname: {self.surname}\n"
            f"Email: {self.email}\nRole: {self.role}\n"
            f"Created At: {self.createdAt}"
        )