from app.nodes.base import Node

class ArrayCreateNode(Node):
    def generate(self):
        inp = self.config["input_field"]
        out = self.config["output_field"]
        return f"{out} = list({inp})"  # просто копія списку, щоб не мутувати вхідний параметр

class ArrayAppendNode(Node):
    def generate(self):
        arr = self.config["array"]
        val = self.config["value"]
        out = self.config.get("output_field", arr)
        return f"{out}.append({val})"

class ArrayPopNode(Node):
    def generate(self):
        arr = self.config["array"]
        index = self.config.get("index")
        out = self.config.get("output_field", arr)
        if index is None:
            return f"{out}.pop()"
        return f"{out}.pop({index})"

class ArrayInsertNode(Node):
    def generate(self):
        arr = self.config["array"]
        index = self.config["index"]
        val = self.config["value"]
        out = self.config.get("output_field", arr)
        return f"{out}.insert({index}, {val})"

class ArrayLengthNode(Node):
    def generate(self):
        arr = self.config["array"]
        out = self.config["output_field"]
        return f"{out} = len({arr})"
    
class ArrayGetNode(Node):
    def generate(self):
        arr = self.config["array"]
        idx = self.config["index"]
        out = self.config["output_field"]

        return f"{out} = {arr}[{idx}] if {idx} < len({arr}) else None"
