class UsernameAlreadyRegisteredError(Exception):
    def __init__(self, username: str):
        super().__init__(f"A user with username '{username}' is already registered")
