from mysql.connector.pooling import MySQLConnectionPool

from app.interfaces.post_repository import PostRepository
from domain.entities.post import Post
from domain.entities.user import User


class MysqlPostRepository(PostRepository):
    def __init__(self, pool: MySQLConnectionPool) -> None:
        self._pool = pool

    def save(self, post: Post) -> None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO post (id, content, author, replies_to, quotes) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    post.id,
                    post.content,
                    post.author.username,
                    post.replies_to.id if post.replies_to else None,
                    post.quotes.id if post.quotes else None,
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def find_by_id(self, post_id: str) -> Post | None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT p.id, p.content, p.author, p.replies_to, p.quotes, "
                "       u.username, u.name, u.surname, u.country "
                "FROM post p "
                "JOIN `user` u ON p.author = u.username "
                "WHERE p.id = %s",
                (post_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_post(row, cursor)
        finally:
            conn.close()

    def delete(self, post_id: str) -> None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM post WHERE id = %s", (post_id,))
            conn.commit()
        finally:
            conn.close()

    def find_latest(self, limit: int = 20) -> list[Post]:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT p.id, p.content, p.author, p.replies_to, p.quotes, "
                "       u.username, u.name, u.surname, u.country "
                "FROM post p "
                "JOIN `user` u ON p.author = u.username "
                "WHERE p.replies_to IS NULL "
                "ORDER BY p.id DESC "
                "LIMIT %s",
                (limit,),
            )
            rows = cursor.fetchall()
            return [self._row_to_post(row, cursor) for row in rows]
        finally:
            conn.close()

    def find_replies(self, post_id: str) -> list[Post]:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT p.id, p.content, p.author, p.replies_to, p.quotes, "
                "       u.username, u.name, u.surname, u.country "
                "FROM post p "
                "JOIN `user` u ON p.author = u.username "
                "WHERE p.replies_to = %s",
                (post_id,),
            )
            rows = cursor.fetchall()
            return [self._row_to_post(row, cursor) for row in rows]
        finally:
            conn.close()

    def _row_to_post(self, row: dict, cursor) -> Post:
        author = User(
            username=row["username"],
            name=row["name"],
            surname=row["surname"],
            country=row["country"],
        )

        replies_to = None
        if row["replies_to"] is not None:
            replies_to = self._load_shallow_post(row["replies_to"], cursor)

        quotes = None
        if row["quotes"] is not None:
            quotes = self._load_shallow_post(row["quotes"], cursor)

        return Post(
            id=row["id"],
            content=row["content"],
            author=author,
            replies_to=replies_to,
            quotes=quotes,
        )

    def _load_shallow_post(self, post_id: str, cursor) -> Post | None:
        cursor.execute(
            "SELECT p.id, p.content, p.author, p.replies_to, p.quotes, "
            "       u.username, u.name, u.surname, u.country "
            "FROM post p "
            "JOIN `user` u ON p.author = u.username "
            "WHERE p.id = %s",
            (post_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        author = User(
            username=row["username"],
            name=row["name"],
            surname=row["surname"],
            country=row["country"],
        )
        return Post(
            id=row["id"],
            content=row["content"],
            author=author,
        )
