import yaml
from app.ir.flow import FlowIR, NodeIR, EdgeIR


def load_flow(path: str) -> FlowIR:
    with open(path) as f:
        raw = yaml.safe_load(f)

    nodes = {
        n["id"]: NodeIR(
            id=n["id"],
            type=n["type"],
            config=n.get("config", {}),
        )
        for n in raw["nodes"]
    }

    edges = [
        EdgeIR(source=e["from"], target=e["to"])
        for e in raw["edges"]
    ]

    return FlowIR(
        name=raw["flow"]["name"],
        nodes=nodes,
        edges=edges,
    )
