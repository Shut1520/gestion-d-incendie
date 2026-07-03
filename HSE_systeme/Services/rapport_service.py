from pathlib import Path

from Models import RapportHseDTO
from Services.protocols import IRapportRepository


class RapportService:
    def __init__(self, repository: IRapportRepository, export_dir: str) -> None:
        self._repository = repository
        self._export_dir = Path(export_dir)
        self._export_dir.mkdir(parents=True, exist_ok=True)

    def build_summary(self) -> RapportHseDTO:
        return self._repository.build_summary()

    def export_report(self) -> tuple[bool, str]:
        content = self._repository.export_text()
        export_path = self._export_dir / "rapport_hse.txt"
        export_path.write_text(content, encoding="utf-8")
        return True, f"Rapport exporté : {export_path}"
