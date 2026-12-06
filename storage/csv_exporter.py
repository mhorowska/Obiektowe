import csv
from typing import List, Dict
from storage.exporter import ResultExporter


class CSVExporter(ResultExporter):
    def export(self, data: List[Dict[str, float]], filepath: str) -> None:
        if not data:
            return
        with open(filepath, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)