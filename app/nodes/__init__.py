from app.nodes.response import JsonResponseNode
from app.nodes.action import MultiplyNode, AddNode, SubtractNode, DivideNode
from app.nodes.dict import DictCreateNode, DictUpdateNode, DictGetNode
from app.nodes.array import ArrayCreateNode, ArrayAppendNode, ArrayPopNode, ArrayInsertNode, ArrayLengthNode

NODE_REGISTRY = {
    "response.json": JsonResponseNode,

    "action.multiply" : MultiplyNode,
    "action.add" : AddNode,
    "action.subtract" : SubtractNode,
    "action.divide" : DivideNode,

    "action.dict_create": DictCreateNode,
    "action.dict_update": DictUpdateNode,
    "action.dict_get": DictGetNode,

    "action.array_create": ArrayCreateNode,
    "action.array_append": ArrayAppendNode,
    "action.array_pop": ArrayPopNode,
    "action.array_insert": ArrayInsertNode,
    "action.array_length": ArrayLengthNode,
}
