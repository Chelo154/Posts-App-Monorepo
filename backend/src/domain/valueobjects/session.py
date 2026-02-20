import jwt


class Session:
    def __init__(self, email: str, secret_key: str):
        self._token = self._generate_token(email, secret_key)

    @property
    def token(self) -> str:
        return self._token

    def _generate_token(self, email: str, secret_key: str) -> str:
        return jwt.encode({"email": email}, secret_key, algorithm="HS256")
