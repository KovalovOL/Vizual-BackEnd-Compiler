

class CodeNode:
    def render(self, indent=0):
        raise NotImplementedError


class Block(CodeNode):
    def __init__(self, indent_delta=0):
        self.lines = []
        self.indent_delta = indent_delta

    def add(self, node):
        self.lines.append(node)

    def render(self, indent=0):
        base = indent + self.indent_delta
        return "\n".join(x.render(base) for x in self.lines)



class Line(CodeNode):
    def __init__(self, text):
        self.text = text

    def render(self, indent=0):
        return " " * indent + self.text


class Function(CodeNode):
    def __init__(self, name, args):
        self.name = name
        self.args = args
        self.decorator = None
        self.body = Block()

    def render(self, indent=0):
        dec = (self.decorator or "")
        head = f"{dec}\nasync def {self.name}({self.args}):" if dec else f"async def {self.name}({self.args}):"
        body = self.body.render(indent + 4)
        return f"{head}\n{body}"



class If(CodeNode):
    def __init__(self, cond):
        self.cond = cond
        self.true = Block()
        self.false = Block()

    def render(self, indent=0):
        s = " " * indent + f"if {self.cond}:\n"
        s += self.true.render(indent + 4) + "\n"
        s += " " * indent + "else:\n"
        s += self.false.render(indent + 4)
        return s
