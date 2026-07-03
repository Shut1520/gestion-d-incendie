from Models import PieceJointeDTO
from Repositories.sqlite_base import DatabaseManager


class SQLitePieceJointeRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_by_incident(self, incident_id: int) -> list[PieceJointeDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM piece_jointe WHERE id_incident=? ORDER BY uploaded_at DESC",
                (incident_id,),
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, piece: PieceJointeDTO) -> bool:
        with self._database.get_connection() as connection:
            connection.execute(
                """
                INSERT INTO piece_jointe (
                    filename, mime_type, storage_path, id_incident, id_action, uploaded_by
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    piece.filename,
                    piece.mime_type,
                    piece.storage_path,
                    piece.id_incident,
                    piece.id_action,
                    piece.uploaded_by,
                ),
            )
            return True

    @staticmethod
    def _map_row(row) -> PieceJointeDTO:
        return PieceJointeDTO(
            id_piece=row["id_piece"],
            filename=row["filename"] or "",
            mime_type=row["mime_type"] or "",
            storage_path=row["storage_path"] or "",
            id_incident=row["id_incident"],
            id_action=row["id_action"],
            uploaded_by=row["uploaded_by"],
            uploaded_at=row["uploaded_at"] or "",
        )
