from dataclasses import dataclass
from typing import Dict, List


@dataclass
class NodeIR:
    id: str
    type: str
    config: dict


@dataclass
class EdgeIR:
    source: str
    target: str


@dataclass
class FlowIR:
    name: str
    nodes: Dict[str, NodeIR]
    edges: List[EdgeIR]

    def next_node(self, node_id: str) -> NodeIR | None:
        for edge in self.edges:
            if edge.source == node_id:
                return self.nodes[edge.target]
        return None
