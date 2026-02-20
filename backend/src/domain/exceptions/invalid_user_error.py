class InvalidUserError(Exception):
    def __init__(self, field: str):
        super().__init__(f"User field '{field}' cannot be empty")
