from typing import TypedDict


class CreatePostRequest(TypedDict):
    token: str
    content: str
