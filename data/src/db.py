import os
import pymysql.cursors


def get_connection():
    """Return a PyMySQL connection using credentials from environment variables.

    Required env vars:
        DB_USER      - database username
        DB_PASSWORD  - database password

    Optional env vars (defaults shown):
        DB_HOST      - database host     (default: mysql.cldevlab.shop)
        DB_NAME      - database name     (default: advgame_01)
    """
    return pymysql.connect(
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD'],
        host=os.environ.get('DB_HOST', 'mysql.cldevlab.shop'),
        database=os.environ.get('DB_NAME', 'advgame_01'),
        cursorclass=pymysql.cursors.DictCursor,
    )
