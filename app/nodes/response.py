from app.nodes.base import Node


class JsonResponseNode(Node):
    def generate(self):
        return f"return {repr(self.config['body'])}"

