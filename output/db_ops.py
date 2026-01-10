import sqlite3

def get_conn():
    return sqlite3.connect("mydb.sqlite3")

def create_table(table, columns):
    conn = get_conn()
    cols = ", ".join(f"{k} {v}" for k, v in columns.items())
    conn.execute(f"CREATE TABLE IF NOT EXISTS {table} ({cols})")
    conn.commit()
    conn.close()

def insert(table, data: dict):
    conn = get_conn()

    keys = []
    placeholders = []
    values = []

    for k, v in data.items():
        keys.append(k)
        placeholders.append("?")
        values.append(v)  # Без eval, просто значення

    sql = f"INSERT INTO {table} ({', '.join(keys)}) VALUES ({', '.join(placeholders)})"
    conn.execute(sql, values)
    conn.commit()
    conn.close()

def select(table, columns=None, where=None):
    conn = get_conn()
    cols = ", ".join(columns) if columns else "*"

    sql = f"SELECT {cols} FROM {table}"
    if where:
        sql += f" WHERE {where}"

    cur = conn.execute(sql)
    rows = [dict(zip([c[0] for c in cur.description], r)) for r in cur.fetchall()]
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