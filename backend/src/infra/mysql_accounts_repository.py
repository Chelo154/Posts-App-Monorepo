from mysql.connector.pooling import MySQLConnectionPool

from app.interfaces.accounts_repository import AccountsRepository
from domain.entities.account import Account


class MysqlAccountsRepository(AccountsRepository):
    def __init__(self, pool: MySQLConnectionPool) -> None:
        self._pool = pool

    def save(self, account: Account) -> None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO `user` (username, name, surname, country) VALUES (%s, %s, %s, %s)",
                (
                    account.user.username,
                    account.user.name,
                    account.user.surname,
                    account.user.country,
                ),
            )
            cursor.execute(
                "INSERT INTO account (email, password, username) VALUES (%s, %s, %s)",
                (
                    str(account.email),
                    account.password.hashed_value,
                    account.user.username,
                ),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def find_by_email(self, email: str) -> Account | None:
        conn = self._pool.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT a.email, a.password, u.username, u.name, u.surname, u.country "
                "FROM account a "
                "JOIN `user` u ON a.username = u.username "
                "WHERE a.email = %s",
                (email,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return Account.from_persistence(
                email=row["email"],
                hashed_password=row["password"],
                username=row["username"],
                name=row["name"],
                surname=row["surname"],
                country=row["country"],
            )
        finally:
            conn.close()
