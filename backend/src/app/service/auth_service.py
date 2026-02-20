from app.exceptions.email_already_registered_error import EmailAlreadyRegisteredError
from app.exceptions.invalid_credentials_error import InvalidCredentialsError
from app.exceptions.username_already_registered_error import (
    UsernameAlreadyRegisteredError,
)
from app.interfaces.accounts_repository import AccountsRepository
from app.interfaces.user_repository import UserRepository
from app.request.login_request import LoginRequest
from app.request.registration_request import RegistrationRequest
from app.response.login_response import LoginResponse
from app.response.registration_response import RegistrationResponse
from domain.entities.account import Account
from domain.valueobjects.session import Session


class AuthService:
    def __init__(
        self,
        accounts_repository: AccountsRepository,
        user_repository: UserRepository,
        secret_key: str,
    ):
        self._accounts_repository = accounts_repository
        self._user_repository = user_repository
        self._secret_key = secret_key

    def register(self, request: RegistrationRequest) -> RegistrationResponse:
        email = request["email"]
        username = request["username"]

        if self._accounts_repository.find_by_email(email) is not None:
            raise EmailAlreadyRegisteredError(email)

        if self._user_repository.find_by_username(username) is not None:
            raise UsernameAlreadyRegisteredError(username)

        account = Account(
            email=email,
            password=request["password"],
            username=username,
            name=request["name"],
            surname=request["surname"],
            country=request["country"],
        )

        self._accounts_repository.save(account)
        self._user_repository.save(account.user)

        return RegistrationResponse(message="Registration completed successfully")

    def login(self, request: LoginRequest) -> LoginResponse:
        email = request["email"]
        password = request["password"]

        account = self._accounts_repository.find_by_email(email)

        if account is None:
            raise InvalidCredentialsError()

        if not account.validate_credentials(email, password):
            raise InvalidCredentialsError()

        session = Session(email, self._secret_key)
        return LoginResponse(token=session.token)
