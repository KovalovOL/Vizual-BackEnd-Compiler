import yaml
from app.ir.flow import FlowIR, NodeIR, EdgeIR


def load_flow(path: str) -> FlowIR:
    with open(path) as f:
        raw = yaml.safe_load(f)

    nodes = {
        n["id"]: NodeIR(n["id"], n["type"], n.get("config", {}))
        for n in raw["nodes"]
    }


    edges = [
        EdgeIR(e["from"], e["to"], e.get("condition"))
        for e in raw["edges"]
    ]

    # # print(nodes)
    # # print("\n\n")
    # print(edges)

    return FlowIR(raw["flow"]["name"], nodes, edges)
