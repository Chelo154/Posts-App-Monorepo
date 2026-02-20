from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.exceptions.post_not_found_error import PostNotFoundError
from app.exceptions.unauthorized_error import UnauthorizedError
from app.request.create_post_request import CreatePostRequest
from app.request.delete_post_request import DeletePostRequest
from app.request.quote_post_request import QuotePostRequest
from app.request.reply_post_request import ReplyPostRequest
from app.service.post_app_service import PostAppService
from domain.exceptions.invalid_post_error import InvalidPostError


def _extract_bearer_token(request: Request) -> str:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return ""
    return auth_header[len("Bearer ") :]


def create_post_routes(post_app_service: PostAppService) -> APIRouter:
    router = APIRouter(prefix="/posts", tags=["posts"])

    @router.get("")
    async def get_latest_posts(limit: int = Query(default=20, ge=1)) -> JSONResponse:
        response = post_app_service.get_latest_posts(limit)
        return JSONResponse(content=response, status_code=200)

    @router.post("", status_code=201)
    async def create_post(request: Request) -> JSONResponse:
        token = _extract_bearer_token(request)
        body = await request.json()

        create_request = CreatePostRequest(
            token=token,
            content=body.get("content", ""),
        )

        try:
            response = post_app_service.create_post(create_request)
            return JSONResponse(content=response, status_code=201)
        except UnauthorizedError as e:
            return JSONResponse(content={"error": str(e)}, status_code=401)
        except InvalidPostError as e:
            return JSONResponse(content={"error": str(e)}, status_code=400)

    @router.get("/{post_id}")
    async def get_post_detail(post_id: str) -> JSONResponse:
        try:
            response = post_app_service.get_post_detail(post_id)
            return JSONResponse(content=response, status_code=200)
        except PostNotFoundError as e:
            return JSONResponse(content={"error": str(e)}, status_code=404)

    @router.delete("/{post_id}")
    async def delete_post(request: Request, post_id: str) -> JSONResponse:
        token = _extract_bearer_token(request)

        delete_request = DeletePostRequest(
            token=token,
            post_id=post_id,
        )

        try:
            response = post_app_service.delete_post(delete_request)
            return JSONResponse(content=response, status_code=200)
        except UnauthorizedError as e:
            return JSONResponse(content={"error": str(e)}, status_code=401)
        except PostNotFoundError as e:
            return JSONResponse(content={"error": str(e)}, status_code=404)

    @router.post("/{post_id}/reply", status_code=201)
    async def reply_post(request: Request, post_id: str) -> JSONResponse:
        token = _extract_bearer_token(request)
        body = await request.json()

        reply_request = ReplyPostRequest(
            token=token,
            content=body.get("content", ""),
            replies_to=post_id,
        )

        try:
            response = post_app_service.reply_post(reply_request)
            return JSONResponse(content=response, status_code=201)
        except UnauthorizedError as e:
            return JSONResponse(content={"error": str(e)}, status_code=401)
        except PostNotFoundError as e:
            return JSONResponse(content={"error": str(e)}, status_code=404)
        except InvalidPostError as e:
            return JSONResponse(content={"error": str(e)}, status_code=400)

    @router.post("/{post_id}/quote", status_code=201)
    async def quote_post(request: Request, post_id: str) -> JSONResponse:
        token = _extract_bearer_token(request)
        body = await request.json()

        quote_request = QuotePostRequest(
            token=token,
            content=body.get("content", ""),
            quotes=post_id,
        )

        try:
            response = post_app_service.quote_post(quote_request)
            return JSONResponse(content=response, status_code=201)
        except UnauthorizedError as e:
            return JSONResponse(content={"error": str(e)}, status_code=401)
        except PostNotFoundError as e:
            return JSONResponse(content={"error": str(e)}, status_code=404)
        except InvalidPostError as e:
            return JSONResponse(content={"error": str(e)}, status_code=400)

    return router
