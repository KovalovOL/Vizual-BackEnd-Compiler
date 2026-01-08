from dataclasses import dataclass
from app.ir.flow import NodeIR


@dataclass
class Step:
    node: NodeIR


@dataclass
class Entrypoint:
    trigger: NodeIR
    steps: list[Step]


@dataclass
class ExecutionModel:
    """
    JSON Structure:
    {
        "entrypoints": [
            {
                "trigger":
                    {
                        "id": str,
                        "type": str,
                        "config": dict
                    },
                "steps": [
                    {
                        "id": str,
                        "type": str,
                        "config": dict
                    },
                    {
                        "id": str,
                        "type": str,
                        "config": dict
                    }
                ]
            },
    }
    """
    entrypoints: list[Entrypoint]
