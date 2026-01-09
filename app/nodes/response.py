from jinja2 import Template
import json
from app.nodes.base import Node

class JsonResponseNode(Node):
    template = Template("return {{ body | tojson }}")  # tojson конвертує у валідний рядок Python/JSON

    def generate(self):
        return self.template.render(body=self.config["body"])
