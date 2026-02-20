class PostNotFoundError(Exception):
    def __init__(self, post_id: str):
        super().__init__(f"Post '{post_id}' not found")
