from typing import TypedDict


class ReplyItem(TypedDict):
    id: str
    content: str
    author: str


class PostDetailResponse(TypedDict):
    id: str
    content: str
    author: str
    replies_to: str | None
    quotes: str | None
    replies: list[ReplyItem]
    like_count: int
