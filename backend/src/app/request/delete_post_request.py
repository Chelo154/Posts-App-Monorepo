from typing import TypedDict


class DeletePostRequest(TypedDict):
    token: str
    post_id: str
