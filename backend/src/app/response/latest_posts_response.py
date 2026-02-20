from typing import TypedDict


class LatestPostItem(TypedDict):
    id: str
    content: str
    author: str


class LatestPostsResponse(TypedDict):
    posts: list[LatestPostItem]
