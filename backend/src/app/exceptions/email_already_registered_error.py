class EmailAlreadyRegisteredError(Exception):
    def __init__(self, email: str):
        super().__init__(f"An account with email '{email}' is already registered")
