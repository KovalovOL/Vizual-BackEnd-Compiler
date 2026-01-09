from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class NodeIR:
    id: str
    type: str
    config: dict


@dataclass
class EdgeIR:
    source: str
    target: str
    condition: Optional[bool] = None


@dataclass
class FlowIR:
    name: str
    nodes: Dict[str, NodeIR]
    edges: List[EdgeIR]

    def outgoing(self, node_id: str) -> list[EdgeIR]:
        return [e for e in self.edges if e.source == node_id]
