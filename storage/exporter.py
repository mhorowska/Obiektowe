from abc import ABC, abstractmethod
from typing import List, Dict


class ResultExporter(ABC):
    """Interfejs (wzorzec Strategii) do zapisu wyników symulacji."""

    @abstractmethod
    def export(self, data: List[Dict[str, float]], filepath: str) -> None:
        pass