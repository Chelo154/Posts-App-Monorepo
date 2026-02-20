class InvalidEmailError(Exception):
    def __init__(self, email: str):
        super().__init__(f"'{email}' is not a valid email address")
