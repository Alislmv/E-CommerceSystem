class User:
    def __init__(self, id, name, surname, email, password, role, createdAt):
        
        self.id = id
        self.name = name
        self.surname = surname
        self.email = email
        self.__password = password
        self.role = role
        self.createdAt = createdAt


    def getFullname(self):
        return f"Name: {self.name}\nSurname: {self.surname}"


    def changePassword(self, newPassword):
        if newPassword != self.__password:
            self.__password == newPassword
            return True

        print("New password cannot be same with old password")
        return False


    def getProfile(self):
        return f"ID: {self.id}\nName: {self.name}\nSurname: {self.surname}\nEmail: {self.email}\nPassword: {self.__password}\nRole: {self.role}\nCreated At: {self.createdAt}"