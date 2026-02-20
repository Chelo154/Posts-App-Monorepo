from mysql.connector.pooling import MySQLConnectionPool


def create_mysql_pool(
    *,
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
    pool_size: int = 5,
) -> MySQLConnectionPool:
    return MySQLConnectionPool(
        pool_name="post_app_pool",
        pool_size=pool_size,
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
    )
