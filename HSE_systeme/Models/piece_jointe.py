from dataclasses import dataclass
from typing import Optional


@dataclass
class PieceJointeDTO:
    id_piece: Optional[int]
    filename: str
    mime_type: str
    storage_path: str
    id_incident: Optional[int]
    id_action: Optional[int]
    uploaded_by: Optional[int]
    uploaded_at: str
