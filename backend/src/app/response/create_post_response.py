from typing import TypedDict


class CreatePostResponse(TypedDict):
    id: str
    content: str
    author: str
