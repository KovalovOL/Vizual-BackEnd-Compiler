from app.nodes import NODE_REGISTRY


class FastAPIGenerator:
    def generate(self, exec_model) -> str:
        handlers = []

        for entry in exec_model.entrypoints:
            handlers.append(self._generate_handler(entry))

        return self._wrap_app(handlers)

    def _generate_handler(self, entry) -> str:
        trigger_cls = NODE_REGISTRY[entry.trigger.type]
        trigger = trigger_cls(entry.trigger.config)

        body = [trigger.generate()]

        for step in entry.steps:
            cls = NODE_REGISTRY[step.node.type]
            node = cls(step.node.config)
            body.append(node.generate())

        return "".join(body)

    def _wrap_app(self, handlers: list[str]) -> str:
        return f"""
from fastapi import FastAPI, APIRouter

app = FastAPI()
router = APIRouter()
{''.join(handlers)}
app.include_router(router)
"""
