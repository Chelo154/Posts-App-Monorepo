from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.exceptions.email_already_registered_error import EmailAlreadyRegisteredError
from app.exceptions.invalid_credentials_error import InvalidCredentialsError
from app.exceptions.username_already_registered_error import (
    UsernameAlreadyRegisteredError,
)
from app.request.login_request import LoginRequest
from app.request.registration_request import RegistrationRequest
from app.service.auth_service import AuthService
from domain.exceptions.invalid_email_error import InvalidEmailError
from domain.exceptions.invalid_password_error import InvalidPasswordError
from domain.exceptions.invalid_user_error import InvalidUserError


def create_auth_routes(auth_service: AuthService) -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["auth"])

    @router.post("/register", status_code=201)
    async def register(request: Request) -> JSONResponse:
        body = await request.json()

        registration_request = RegistrationRequest(
            email=body.get("email", ""),
            password=body.get("password", ""),
            username=body.get("username", ""),
            name=body.get("name", ""),
            surname=body.get("surname", ""),
            country=body.get("country", ""),
        )

        try:
            response = auth_service.register(registration_request)
            return JSONResponse(content=response, status_code=201)
        except (InvalidEmailError, InvalidPasswordError, InvalidUserError) as e:
            return JSONResponse(
                content={"error": str(e)},
                status_code=400,
            )
        except EmailAlreadyRegisteredError as e:
            return JSONResponse(
                content={"error": str(e)},
                status_code=409,
            )
        except UsernameAlreadyRegisteredError as e:
            return JSONResponse(
                content={"error": str(e)},
                status_code=409,
            )

    @router.post("/login")
    async def login(request: Request) -> JSONResponse:
        body = await request.json()

        login_request = LoginRequest(
            email=body.get("email", ""),
            password=body.get("password", ""),
        )

        try:
            response = auth_service.login(login_request)
            return JSONResponse(content=response, status_code=200)
        except InvalidCredentialsError as e:
            return JSONResponse(
                content={"error": str(e)},
                status_code=401,
            )

    return router
