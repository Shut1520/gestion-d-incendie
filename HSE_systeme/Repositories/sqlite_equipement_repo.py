from Models import EquipementDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteEquipementRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[EquipementDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT e.*, s.nom AS nom_site
                FROM equipement e
                LEFT JOIN site s ON s.id_site = e.id_site
                ORDER BY e.nom
                """
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, equipement: EquipementDTO) -> bool:
        with self._database.get_connection() as connection:
            if equipement.id_equip:
                connection.execute(
                    """
                    UPDATE equipement
                    SET nom=?, type_equip=?, localisation=?, id_site=?
                    WHERE id_equip=?
                    """,
                    (
                        equipement.nom,
                        equipement.type_equip,
                        equipement.localisation,
                        equipement.id_site,
                        equipement.id_equip,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO equipement (nom, type_equip, localisation, id_site)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        equipement.nom,
                        equipement.type_equip,
                        equipement.localisation,
                        equipement.id_site,
                    ),
                )
            return True

    def delete(self, equipement_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM equipement WHERE id_equip=?", (equipement_id,))
            return True

    @staticmethod
    def _map_row(row) -> EquipementDTO:
        return EquipementDTO(
            id_equip=row["id_equip"],
            nom=row["nom"],
            type_equip=row["type_equip"] or "",
            localisation=row["localisation"] or "",
            id_site=row["id_site"],
            nom_site=row["nom_site"] or "",
        )
