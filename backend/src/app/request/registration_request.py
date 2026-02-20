from typing import TypedDict


class RegistrationRequest(TypedDict):
    email: str
    password: str
    username: str
    name: str
    surname: str
    country: str
