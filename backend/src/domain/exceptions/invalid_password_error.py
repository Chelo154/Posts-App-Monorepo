class InvalidPasswordError(Exception):
    def __init__(self):
        super().__init__("Password cannot be empty")
