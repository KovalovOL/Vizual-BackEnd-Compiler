from app.nodes.base import Node

class DbCreateNode(Node):
    def generate(self):
        table = self.config["table"]
        columns = self.config["columns"]  # { "id": "INTEGER", "name": "TEXT" }
        return f"create_table('{table}', {columns})"

class DbInsertNode(Node):
    def generate(self):
        table = self.config["table"]
        data = self.config["data"]

        # перетворюємо ключі, які починаються на body./query./path. у валідні змінні
        def emit_val(v):
            if isinstance(v, str) and v.startswith(("body.", "query.", "path.")):
                return v.replace(".", ".")  # body.id → body.id у Python
            return repr(v)  # інші літерали "строка" → "строка", True → True

        items = {k: emit_val(v) for k, v in data.items()}
        return f"insert('{table}', {items})"

class DbSelectNode(Node):
    def generate(self):
        table = self.config["table"]
        cols = self.config.get("columns")
        where = self.config.get("where")
        out = self.config.get("output_field")

        # якщо where вказано, перетворюємо body.id → body.id
        if where and isinstance(where, str):
            where = where.replace("body.", "body.").replace("query.", "query.").replace("path.", "path.")

        cols_str = cols if cols else None

        if out:
            return f"{out} = select('{table}', columns={cols_str}, where={repr(where) if where else None})"
        return f"select('{table}', columns={cols_str}, where={repr(where) if where else None})"


class DbDeleteNode(Node):
    def generate(self):
        table = self.config["table"]
        where = self.config.get("where")

        # Якщо where заданий, підставляємо body/query/path як Python вираз
        if where and isinstance(where, str):
            where_expr = where
            for prefix in ("body.", "query.", "path."):
                where_expr = where_expr.replace(prefix, prefix)  # для Python це просто body.id → body.id
            # wrap в SQL рядок для db_ops
            where_str = f"f\"{where_expr}\""
        else:
            where_str = "None"

        return f"delete('{table}', where={where_str})"

