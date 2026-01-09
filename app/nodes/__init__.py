from app.nodes.http import HttpTriggerNode
from app.nodes.response import JsonResponseNode
from app.nodes.action import MultiplyNode, AddNode, SubtractNode, DivideNode

NODE_REGISTRY = {
    "http.trigger": HttpTriggerNode,
    "response.json": JsonResponseNode,

    "action.multiply" : MultiplyNode,
    "action.add" : AddNode,
    "action.subtract" : SubtractNode,
    "action.divide" : DivideNode,
}
