from Models import InspectionDTO, InspectionRisqueDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteInspectionRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[InspectionDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT i.*,
                       COALESCE(e.nom || ' ' || e.prenom, u.username) AS nom_inspecteur,
                       s.nom AS nom_site
                FROM inspection i
                LEFT JOIN utilisateur u ON u.id_user = i.id_inspecteur
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                LEFT JOIN site s ON s.id_site = i.id_site
                ORDER BY i.date_inspection DESC
                """
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, inspection: InspectionDTO) -> bool:
        with self._database.get_connection() as connection:
            if inspection.id_inspection:
                connection.execute(
                    """
                    UPDATE inspection
                    SET date_inspection=?, id_inspecteur=?, id_site=?, resultat=?, rapport=?
                    WHERE id_inspection=?
                    """,
                    (
                        inspection.date_inspection,
                        inspection.id_inspecteur,
                        inspection.id_site,
                        inspection.resultat,
                        inspection.rapport,
                        inspection.id_inspection,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO inspection (date_inspection, id_inspecteur, id_site, resultat, rapport)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        inspection.date_inspection,
                        inspection.id_inspecteur,
                        inspection.id_site,
                        inspection.resultat,
                        inspection.rapport,
                    ),
                )
            return True

    def delete(self, inspection_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM inspection WHERE id_inspection=?", (inspection_id,))
            return True

    def link_risque(self, link: InspectionRisqueDTO) -> bool:
        with self._database.get_connection() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO inspection_risque (id_inspection, id_risque, resultat)
                VALUES (?, ?, ?)
                """,
                (link.id_inspection, link.id_risque, link.resultat),
            )
            return True

    def get_risques(self, inspection_id: int) -> list[InspectionRisqueDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT ir.*, r.titre AS titre_risque
                FROM inspection_risque ir
                JOIN risque r ON r.id_risque = ir.id_risque
                WHERE ir.id_inspection=?
                """,
                (inspection_id,),
            ).fetchall()
            return [
                InspectionRisqueDTO(
                    id_inspection=row["id_inspection"],
                    id_risque=row["id_risque"],
                    resultat=row["resultat"] or "",
                    titre_risque=row["titre_risque"] or "",
                )
                for row in rows
            ]

    @staticmethod
    def _map_row(row) -> InspectionDTO:
        return InspectionDTO(
            id_inspection=row["id_inspection"],
            date_inspection=row["date_inspection"] or "",
            id_inspecteur=row["id_inspecteur"],
            id_site=row["id_site"],
            resultat=row["resultat"] or "a_verifier",
            rapport=row["rapport"] or "",
            nom_inspecteur=row["nom_inspecteur"] or "",
            nom_site=row["nom_site"] or "",
        )
