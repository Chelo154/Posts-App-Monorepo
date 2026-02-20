from typing import TypedDict


class QuotePostRequest(TypedDict):
    token: str
    content: str
    quotes: str
