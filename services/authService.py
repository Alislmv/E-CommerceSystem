from models.customer import Customer
import uuid
import datetime

class AuthService:
    def __init__(self, userRepository):
        self.userRepository = userRepository

    def authenticate(self, username, password):
        user = self.userRepository.getUserByUsername(username)
        if user and user.password == password:
            return True
        return False

    def register(self, name, surname, email, password, role):
        if self.userRepository.getUserByEmail(email):
            raise ValueError("Email already exists")
        newUser = Customer(
            id=str(uuid.uuid4()),
            name=name,
            surname=surname,
            email=email,
            password=password,
            role=role,
            createdAt=datetime.now()
        )
        self.userRepository.addUser(newUser)
        return newUser