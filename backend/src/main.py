import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.interfaces.accounts_repository import AccountsRepository
from app.interfaces.post_repository import PostRepository
from app.interfaces.user_repository import UserRepository
from app.routes.auth_routes import create_auth_routes
from app.routes.post_routes import create_post_routes
from app.service.auth_service import AuthService
from app.service.post_app_service import PostAppService

load_dotenv()


def _build_in_memory_repos() -> tuple[
    AccountsRepository, UserRepository, PostRepository
]:
    from infra.in_memory_accounts_repository import InMemoryAccountsRepository
    from infra.in_memory_post_repository import InMemoryPostRepository
    from infra.in_memory_user_repository import InMemoryUserRepository

    return (
        InMemoryAccountsRepository(),
        InMemoryUserRepository(),
        InMemoryPostRepository(),
    )


def _build_mysql_repos() -> tuple[AccountsRepository, UserRepository, PostRepository]:
    from infra.mysql_accounts_repository import MysqlAccountsRepository
    from infra.mysql_connection import create_mysql_pool
    from infra.mysql_post_repository import MysqlPostRepository
    from infra.mysql_user_repository import MysqlUserRepository

    pool = create_mysql_pool(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        port=int(os.environ.get("MYSQL_PORT", "3307")),
        user=os.environ.get("MYSQL_USER", "post_app_user"),
        password=os.environ.get("MYSQL_PASSWORD", "post_app_pass"),
        database=os.environ.get("MYSQL_DATABASE", "post_app"),
    )
    return (
        MysqlAccountsRepository(pool),
        MysqlUserRepository(pool),
        MysqlPostRepository(pool),
    )


def _build_dynamodb_repos() -> tuple[
    AccountsRepository, UserRepository, PostRepository
]:
    from infra.dynamodb_accounts_repository import DynamoDBAccountsRepository
    from infra.dynamodb_connection import create_dynamodb_resource
    from infra.dynamodb_post_repository import DynamoDBPostRepository
    from infra.dynamodb_table_setup import create_tables
    from infra.dynamodb_user_repository import DynamoDBUserRepository

    endpoint_url = os.environ.get("DYNAMODB_ENDPOINT_URL", "http://localhost:4566")
    dynamo = create_dynamodb_resource(endpoint_url=endpoint_url)
    create_tables(dynamo)
    return (
        DynamoDBAccountsRepository(dynamo),
        DynamoDBUserRepository(dynamo),
        DynamoDBPostRepository(dynamo),
    )


def create_app() -> FastAPI:
    secret_key = os.environ["JWT_SECRET_KEY"]
    db_type = os.environ.get("DB_TYPE", "memory")

    if db_type == "mysql":
        accounts_repository, user_repository, post_repository = _build_mysql_repos()
    elif db_type == "dynamodb":
        accounts_repository, user_repository, post_repository = _build_dynamodb_repos()
    else:
        accounts_repository, user_repository, post_repository = _build_in_memory_repos()

    auth_service = AuthService(accounts_repository, user_repository, secret_key)
    post_app_service = PostAppService(
        post_repository, accounts_repository, user_repository, secret_key
    )

    fastapi_app = FastAPI(title="Post App", version="0.1.0")

    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    fastapi_app.include_router(create_auth_routes(auth_service))
    fastapi_app.include_router(create_post_routes(post_app_service))

    return fastapi_app


app = create_app()
