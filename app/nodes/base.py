from abc import ABC, abstractmethod


class Node(ABC):
    def __init__(self, config: dict):
        self.config = config

    @abstractmethod
    def generate(self) -> str:
        pass
