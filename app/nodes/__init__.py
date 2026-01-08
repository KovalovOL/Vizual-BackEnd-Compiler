from app.nodes.http import HttpTriggerNode
from app.nodes.response import JsonResponseNode

NODE_REGISTRY = {
    "http.trigger": HttpTriggerNode,
    "response.json": JsonResponseNode,
}
