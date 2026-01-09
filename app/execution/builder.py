from app.execution.model import ExecutionModel, Entrypoint, ActionStep, BranchStep
from app.ir.flow import FlowIR, NodeIR


def build_execution_model(flow: FlowIR) -> ExecutionModel:
    entrypoints = []

    for node in flow.nodes.values():
        if node.type == "http.trigger":
            root = build_step(flow, node)
            entrypoints.append(Entrypoint(node, root))
    
    result = ExecutionModel(entrypoints)
    print(result)
    return ExecutionModel(entrypoints)


def build_step(flow: FlowIR, node: NodeIR):
    outgoing = flow.outgoing(node.id)

    if node.type == "condition":
        true_edge = next(e for e in outgoing if e.condition is True)
        false_edge = next(e for e in outgoing if e.condition is False)

        return BranchStep(
            node=node,
            true_branch=build_step(flow, flow.nodes[true_edge.target]),
            false_branch=build_step(flow, flow.nodes[false_edge.target]),
        )

    if not outgoing:
        return ActionStep(node, None)

    return ActionStep(
        node=node,
        next=build_step(flow, flow.nodes[outgoing[0].target]),
    )
