from app.nodes.response import JsonResponseNode
from app.nodes.action import MultiplyNode, AddNode, SubtractNode, DivideNode
from app.nodes.dict import DictCreateNode, DictUpdateNode, DictGetNode

NODE_REGISTRY = {
    "response.json": JsonResponseNode,

    "action.multiply" : MultiplyNode,
    "action.add" : AddNode,
    "action.subtract" : SubtractNode,
    "action.divide" : DivideNode,

    "action.dict_create": DictCreateNode,
    "action.dict_update": DictUpdateNode,
    "action.dict_get": DictGetNode,
}
