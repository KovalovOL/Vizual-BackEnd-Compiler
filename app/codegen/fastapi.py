from app.codegen.ast import Function, If, Line, Block
from app.execution.model import ActionStep, BranchStep
from app.nodes import NODE_REGISTRY

class FastAPIGenerator:
    def __init__(self):
        self.header = Block()
        self.header.add(Line("from fastapi import FastAPI, Query, Path"))
        self.header.add(Line("from pydantic import BaseModel"))
        self.header.add(Line("from output.db_ops import create_table, insert, select, delete"))
        self.header.add(Line(""))
        self.header.add(Line("app = FastAPI()"))
        self.header.add(Line(""))
        self.startup = Block()

        self.body_models = {}

    def generate(self, model):
        self.functions = []

        for entry in model.entrypoints:
            print(entry.trigger.type)
            if entry.trigger.type == "system.startup":
                self._emit_startup(entry)
            else:
                self.functions.append(self._emit_entry(entry))

        header = self.header.render()
        startup = self.startup.render()
        funcs = "\n\n".join(fn.render() for fn in self.functions)

        return f"{header}\n\n{startup}\n\n{funcs}"

    def _emit_body_model(self, name, schema):
        if name in self.body_models:
            return

        self.body_models[name] = True

        self.header.add(Line(f"class {name}(BaseModel):"))
        for field, typ in schema.items():
            self.header.add(Line(f"    {field}: {typ}"))
        self.header.add(Line(""))
    
    def _emit_startup(self, entry):
        self.startup.add(Line("@app.on_event(\"startup\")"))
        self.startup.add(Line("def __system_startup():"))

        body = Block(indent_delta=4)
        self._emit_step(entry.root.next, body)

        self.startup.add(body)
        self.startup.add(Line(""))

    def _emit_entry(self, entry):
        cfg = entry.trigger.config

        query_params = cfg.get("query_params", {})
        path_params  = cfg.get("path_params", {})
        body_schema  = cfg.get("body_schema", {})

        args = []

        if body_schema:
            body_model = f"{entry.trigger.id.capitalize()}Body"
            self._emit_body_model(body_model, body_schema)
            args.append(f"body: {body_model}")
        
        for name, typ in path_params.items():
            args.append(f"{name}: {typ} = Path(...)")

        for name, typ in query_params.items():
            args.append(f"{name}: {typ} = Query(...)")


        fn = Function(entry.trigger.id, ", ".join(args))
        fn.decorator = f"@app.{cfg['method'].lower()}('{cfg['path']}')"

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
