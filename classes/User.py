class User:
    def __init__(self, email, first_name=None, last_name=None):
        self.email = email
        self.first_name = first_name
        self.last_name = last_name

    def login(self, email, password):
        pass

    def logout(self):
        pass