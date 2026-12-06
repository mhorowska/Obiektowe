import json
from typing import List, Dict
from storage.exporter import ResultExporter


class JSONExporter(ResultExporter):
    def export(self, data: List[Dict[str, float]], filepath: str) -> None:
        with open(filepath, mode="w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)