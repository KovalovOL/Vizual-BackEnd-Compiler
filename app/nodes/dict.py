from app.nodes.base import Node

class DictCreateNode(Node):
    def generate(self):
        k = self.config["key"]
        v = self.config["value"]
        out = self.config["output_field"]
        return f"{out} = {{ {k}: {v} }}"
    
class DictUpdateNode(Node):
    def generate(self):
        d = self.config["dict"]
        k = self.config["key"]
        v = self.config["value"]

        if isinstance(k, str) and not k.startswith(("body.", "query.", "path.")):
            k = f'"{k}"'

        return f"{d}[{k}] = {v}"
    
class DictGetNode(Node):
    def generate(self):
        d = self.config["dict"]
        k = self.config["key"]
        out = self.config["output_field"]

        if isinstance(k, str) and not k.startswith(("body.", "query.", "path.")):
            k = f'"{k}"'

        return f"{out} = {d}[{k}]"
