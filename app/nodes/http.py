from app.nodes.base import Node


class HttpTriggerNode(Node):
    def generate(self) -> str:
        method = self.config["method"].lower()
        path = self.config["path"]

        return f"""
@router.{method}("{path}")
async def handler():
"""
