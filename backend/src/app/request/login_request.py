from typing import TypedDict


class LoginRequest(TypedDict):
    email: str
    password: str
