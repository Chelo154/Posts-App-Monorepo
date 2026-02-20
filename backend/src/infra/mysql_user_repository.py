from mysql.connector.pooling import MySQLConnectionPool

from app.interfaces.user_repository import UserRepository
from domain.entities.user import User


class MysqlUserRepository(UserRepository):
    def __init__(self, pool: MySQLConnectionPool) -> None:
        self._pool = pool

    def save(self, user: User) -> None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO `user` (username, name, surname, country) "
                "VALUES (%s, %s, %s, %s) "
                "ON DUPLICATE KEY UPDATE name = VALUES(name), surname = VALUES(surname), country = VALUES(country)",
                (user.username, user.name, user.surname, user.country),
            )
            conn.commit()
        finally:
            conn.close()

    def find_by_username(self, username: str) -> User | None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT username, name, surname, country FROM `user` WHERE username = %s",
                (username,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return User(
                username=row["username"],
                name=row["name"],
                surname=row["surname"],
                country=row["country"],
            )
        finally:
            conn.close()
