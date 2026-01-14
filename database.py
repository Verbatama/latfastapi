import sqlite3

def get_db_conn():
    conn = sqlite3.connect("database.sqlite")
    conn.row_factory = sqlite3.Row

    return conn
