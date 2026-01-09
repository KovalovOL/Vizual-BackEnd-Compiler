from app.nodes.base import Node

class MultiplyNode(Node):
    def generate(self):
        return f"{self.config["output_field"]} = {self.config["input_field"]} * {self.config["factor"]}"
    
class AddNode(Node):
    def generate(self):
        return f"{self.config["output_field"]} = {self.config["input_field"]} + {self.config["factor"]}"
    
class SubtractNode(Node):
    def generate(self):
        return f"{self.config["output_field"]} = {self.config["input_field"]} - {self.config["factor"]}"
    
class DivideNode(Node):
    def generate(self):
        return f"{self.config["output_field"]} = {self.config["input_field"]} / {self.config["factor"]}"