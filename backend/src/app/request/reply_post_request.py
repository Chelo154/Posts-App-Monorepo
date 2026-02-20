from typing import TypedDict


class ReplyPostRequest(TypedDict):
    token: str
    content: str
    replies_to: str
