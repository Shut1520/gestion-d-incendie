from Models import RisqueDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteRisqueRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[RisqueDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT r.*, COALESCE(e.nom || ' ' || e.prenom, u.username) AS nom_detecteur
                FROM risque r
                LEFT JOIN utilisateur u ON u.id_user = r.detecte_par
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                ORDER BY r.niveau_risque DESC, r.date_detection DESC
                """
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, risque: RisqueDTO) -> bool:
        with self._database.get_connection() as connection:
            if risque.id_risque:
                connection.execute(
                    """
                    UPDATE risque
                    SET categorie=?, titre=?, description=?, probabilite=?, gravite=?,
                        niveau_risque=?, detecte_par=?, date_detection=?
                    WHERE id_risque=?
                    """,
                    (
                        risque.categorie,
                        risque.titre,
                        risque.description,
                        risque.probabilite,
                        risque.gravite,
                        risque.niveau_risque,
                        risque.detecte_par,
                        risque.date_detection,
                        risque.id_risque,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO risque (
                        categorie, titre, description, probabilite, gravite,
                        niveau_risque, detecte_par, date_detection
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        risque.categorie,
                        risque.titre,
                        risque.description,
                        risque.probabilite,
                        risque.gravite,
                        risque.niveau_risque,
                        risque.detecte_par,
                        risque.date_detection,
                    ),
                )
            return True

    def delete(self, risque_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM risque WHERE id_risque=?", (risque_id,))
            return True

    @staticmethod
    def _map_row(row) -> RisqueDTO:
        return RisqueDTO(
            id_risque=row["id_risque"],
            categorie=row["categorie"] or "",
            titre=row["titre"] or "",
            description=row["description"] or "",
            probabilite=row["probabilite"] or "moyenne",
            gravite=row["gravite"] or "moyenne",
            niveau_risque=row["niveau_risque"] or 0,
            detecte_par=row["detecte_par"],
            date_detection=row["date_detection"] or "",
            nom_detecteur=row["nom_detecteur"] or "",
        )
