from app.codegen.ast import Function, If, Line
from app.execution.model import ActionStep, BranchStep
from app.nodes import NODE_REGISTRY

class FastAPIGenerator:

    def generate(self, model):
        functions = []

        for entry in model.entrypoints:
            functions.append(self._emit_entry(entry))

        body = "\n\n".join(f.render() for f in functions)

        return f"""
from fastapi import FastAPI

app = FastAPI()

{body}
"""

    def _emit_entry(self, entry):
        schema = entry.trigger.config.get("body_schema", {})
        args = ", ".join(f"{name}: {typ}" for name, typ in schema.items())
        fn = Function(
            name="handler",
            args=args,
        )
        fn.decorator = f"@app.{entry.trigger.config['method'].lower()}('{entry.trigger.config['path']}')"
        
        self._emit_step(entry.root.next, fn.body)
        return fn

    def _emit_step(self, step, block):
        if isinstance(step, ActionStep):
            node = NODE_REGISTRY[step.node.type](step.node.config)
            block.add(Line(node.generate()))

            if step.next:
                self._emit_step(step.next, block)

        elif isinstance(step, BranchStep):
            cond = step.node.config
            
            match step.node.config.get("type"):
                case "equals":
                    oper = "=="
                case "not_equals":
                    oper = "!="
                case "greater_equals":
                    oper = ">="
                case "less_equals":
                    oper = "<="
                case "greater":
                    oper = ">"
                case "less":
                    oper = "<"
                case _:
                    raise ValueError(f"Unknown condition type: {step.node.config.get('type')}")

            expr = f"{cond['left']} {oper} {cond['right']}"
            if_node = If(expr)
            block.add(if_node)

            self._emit_step(step.true_branch, if_node.true)
            self._emit_step(step.false_branch, if_node.false)
