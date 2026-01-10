from app.nodes.base import Node
import json
import re

VAR_PATTERN = re.compile(r"%(.+?)%")  # шукаємо %...%

class JsonResponseNode(Node):
    def generate(self):
        body = self.config["body"]

        def emit(v):
            if isinstance(v, str):
                # шукаємо %...% → рядок literal
                m = VAR_PATTERN.fullmatch(v)
                if m:
                    return json.dumps(m.group(1))  # wrap у лапки
                # інакше → змінна
                return v

            if isinstance(v, bool):
                return "True" if v else "False"
            
            if isinstance(v, (int, float)):
                return str(v)

            if isinstance(v, dict):
                items = [f"{json.dumps(k)}: {emit(val)}" for k, val in v.items()]
                return "{" + ", ".join(items) + "}"

            raise TypeError(f"Unsupported type: {type(v)}")

        return f"return {emit(body)}"
