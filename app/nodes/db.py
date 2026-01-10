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
        
        def compile_insert_value(v):
            if isinstance(v, str):
                # %value% → string literal (без %)
                if v.startswith("%") and v.endswith("%"):
                    return repr(v[1:-1])
                
                # Все інше → змінна Python (як у right частині condition)
                return v  # буде вставлено як змінна
            
            if isinstance(v, bool):
                return repr(v)
            
            if v is None:
                return "None"
            
            return repr(v)
        
        items = {}
        for k, v in data.items():
            items[k] = compile_insert_value(v)
        
        # Формуємо рядок вручну, щоб уникнути зайвих лапок
        items_str = "{"
        for k, v in items.items():
            items_str += f"'{k}': {v}, "
        items_str = items_str.rstrip(", ") + "}"
        
        return f"insert('{table}', {items_str})"



OP_MAP = {
    "equals": "=",
    "not_equals": "!=",
    "greater": ">",
    "greater_equals": ">=",
    "less": "<",
    "less_equals": "<="
}

def compile_sql_side(val, is_left: bool):
    """
    LEFT  → SQL identifier
    RIGHT → Python value
    """
    if isinstance(val, str):
        val = val.strip()

        # %column% → SQL column name
        if val.startswith("%") and val.endswith("%"):
            return val[1:-1]

        # quoted string → SQL literal
        if val.startswith(("'", '"')):
            return val

        # Python variable → f-string
        return f"{{{val}}}"

    if isinstance(val, bool):
        return "1" if val else "0"

    return str(val)


class DbDeleteNode(Node):
    def generate(self):
        table = self.config["table"]
        cond = self.config.get("condition")

        if cond:
            op = OP_MAP[cond["type"]]
            left = compile_sql_side(cond["left"], True)
            right = compile_sql_side(cond["right"], False)
            where = f'f"{left} {op} {right}"'
        else:
            where = "None"

        return f"delete('{table}', where={where})"


class DbSelectNode(Node):
    def generate(self):
        table = self.config["table"]
        out = self.config.get("output_field")
        cond = self.config.get("condition")

        print("COND", cond)
        if cond:
            op = OP_MAP[cond["type"]]
            left = compile_sql_side(cond["left"], True)
            right = compile_sql_side(cond["right"], False)
            where = f'f"{left} {op} {right}"'
        else:
            where = "None"

        if out:
            return f"{out} = select('{table}', where={where})"
        return f"select('{table}', where={where})"