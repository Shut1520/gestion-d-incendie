from pathlib import Path

from Models import PieceJointeDTO
from Services.protocols import IPieceJointeRepository


class PieceJointeService:
    def __init__(self, repository: IPieceJointeRepository, upload_dir: str) -> None:
        self._repository = repository
        self._upload_dir = Path(upload_dir)
        self._upload_dir.mkdir(parents=True, exist_ok=True)

    def list_by_incident(self, incident_id: int) -> list[PieceJointeDTO]:
        return self._repository.get_by_incident(incident_id)

    def register_file(
        self,
        filename: str,
        content: bytes,
        incident_id: int,
        uploaded_by: int,
    ) -> tuple[bool, str]:
        if not filename.strip():
            return False, "Nom de fichier invalide."
        safe_name = filename.replace(" ", "_")
        storage_path = self._upload_dir / safe_name
        storage_path.write_bytes(content)
        piece = PieceJointeDTO(
            id_piece=None,
            filename=safe_name,
            mime_type="application/octet-stream",
            storage_path=str(storage_path),
            id_incident=incident_id,
            id_action=None,
            uploaded_by=uploaded_by,
            uploaded_at="",
        )
        self._repository.save(piece)
        return True, "Pièce jointe enregistrée."
