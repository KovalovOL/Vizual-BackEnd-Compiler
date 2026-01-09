from dataclasses import dataclass
from app.ir.flow import NodeIR


class Step:
    pass


@dataclass
class ActionStep(Step):
    node: NodeIR
    next: Step | None

@dataclass
class BranchStep(Step):
    node: NodeIR
    true_branch: Step
    false_branch: Step

@dataclass
class Entrypoint:
    trigger: NodeIR
    root: Step

@dataclass
class ExecutionModel:
    entrypoints: list[Entrypoint]
