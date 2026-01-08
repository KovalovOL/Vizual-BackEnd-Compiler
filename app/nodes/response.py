from app.nodes.base import Node


class JsonResponseNode(Node):
    def generate(self) -> str:
        body = self.config["body"]
        return f"    return {repr(body)}\n"
