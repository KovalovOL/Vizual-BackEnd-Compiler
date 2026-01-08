from app.execution.model import ExecutionModel, Entrypoint, Step
from app.ir.flow import FlowIR


def build_execution_model(flow: FlowIR) -> ExecutionModel:
    entrypoints = []

    for node in flow.nodes.values():
        if node.type == "http.trigger":
            steps = []
            current = node

            while True:
                next_node = flow.next_node(current.id)
                if not next_node:
                    break
                steps.append(Step(next_node))
                current = next_node

            entrypoints.append(Entrypoint(node, steps))

    return ExecutionModel(entrypoints)
