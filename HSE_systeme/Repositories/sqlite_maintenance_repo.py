from Models import MaintenanceDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteMaintenanceRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[MaintenanceDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT m.*, eq.nom AS nom_equipement,
                       e.nom || ' ' || e.prenom AS nom_technicien
                FROM maintenance m
                LEFT JOIN equipement eq ON eq.id_equip = m.id_equip
                LEFT JOIN employe e ON e.id_employe = m.technicien_id
                ORDER BY m.date_maintenance DESC
                """
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, maintenance: MaintenanceDTO) -> bool:
        with self._database.get_connection() as connection:
            if maintenance.id_maintenance:
                connection.execute(
                    """
                    UPDATE maintenance
                    SET id_equip=?, date_maintenance=?, type_maintenance=?, technicien_id=?, notes=?
                    WHERE id_maintenance=?
                    """,
                    (
                        maintenance.id_equip,
                        maintenance.date_maintenance,
                        maintenance.type_maintenance,
                        maintenance.technicien_id,
                        maintenance.notes,
                        maintenance.id_maintenance,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO maintenance (id_equip, date_maintenance, type_maintenance, technicien_id, notes)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        maintenance.id_equip,
                        maintenance.date_maintenance,
                        maintenance.type_maintenance,
                        maintenance.technicien_id,
                        maintenance.notes,
                    ),
                )
            return True

    def delete(self, maintenance_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM maintenance WHERE id_maintenance=?", (maintenance_id,))
            return True

    @staticmethod
    def _map_row(row) -> MaintenanceDTO:
        return MaintenanceDTO(
            id_maintenance=row["id_maintenance"],
            id_equip=row["id_equip"],
            date_maintenance=row["date_maintenance"] or "",
            type_maintenance=row["type_maintenance"] or "",
            technicien_id=row["technicien_id"],
            notes=row["notes"] or "",
            nom_equipement=row["nom_equipement"] or "",
            nom_technicien=row["nom_technicien"] or "",
        )
