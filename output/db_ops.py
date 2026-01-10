import sqlite3

def get_conn():
    return sqlite3.connect("mydb.sqlite3")

def create_table(table_name: str, columns: dict):
    conn = get_conn()
    cols = ", ".join(f"{k} {v}" for k, v in columns.items())
    conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({cols})")
    conn.commit()
    conn.close()

def insert(table_name: str, data: dict):
    conn = get_conn()
    keys = ", ".join(data.keys())
    placeholders = ", ".join("?" for _ in data)
    conn.execute(f"INSERT INTO {table_name} ({keys}) VALUES ({placeholders})", tuple(data.values()))
    conn.commit()
    conn.close()

def select(table_name: str, columns: list = None, where: str = None):
    conn = get_conn()
    cols = ", ".join(columns) if columns else "*"
    sql = f"SELECT {cols} FROM {table_name}"
    if where:
        sql += f" WHERE {where}"
    cur = conn.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return rows

def delete(table_name: str, where: str = None):
    conn = get_conn()
    sql = f"DELETE FROM {table_name}"
    if where:
        sql += f" WHERE {where}"
    conn.execute(sql)
    conn.commit()
    conn.close()
