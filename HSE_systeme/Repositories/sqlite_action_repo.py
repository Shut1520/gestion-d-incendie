from Models import ActionCorrectiveDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteActionCorrectiveRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[ActionCorrectiveDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT a.*,
                       COALESCE(e.nom || ' ' || e.prenom, u.username) AS nom_responsable,
                       i.reference_code AS reference_incident,
                       r.titre AS titre_risque
                FROM action_corrective a
                LEFT JOIN utilisateur u ON u.id_user = a.responsable_id
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                LEFT JOIN incident i ON i.id_incident = a.id_incident
                LEFT JOIN risque r ON r.id_risque = a.id_risque
                ORDER BY a.date_echeance ASC
                """
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, action: ActionCorrectiveDTO) -> bool:
        with self._database.get_connection() as connection:
            if action.id_action:
                connection.execute(
                    """
                    UPDATE action_corrective
                    SET id_incident=?, id_risque=?, description=?, responsable_id=?,
                        date_echeance=?, statut=?, commentaire_cloture=?
                    WHERE id_action=?
                    """,
                    (
                        action.id_incident,
                        action.id_risque,
                        action.description,
                        action.responsable_id,
                        action.date_echeance,
                        action.statut,
                        action.commentaire_cloture,
                        action.id_action,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO action_corrective (
                        id_incident, id_risque, description, responsable_id,
                        date_echeance, statut, commentaire_cloture
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        action.id_incident,
                        action.id_risque,
                        action.description,
                        action.responsable_id,
                        action.date_echeance,
                        action.statut,
                        action.commentaire_cloture,
                    ),
                )
            return True

    def delete(self, action_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM action_corrective WHERE id_action=?", (action_id,))
            return True

    @staticmethod
    def _map_row(row) -> ActionCorrectiveDTO:
        return ActionCorrectiveDTO(
            id_action=row["id_action"],
            id_incident=row["id_incident"],
            id_risque=row["id_risque"],
            description=row["description"] or "",
            responsable_id=row["responsable_id"],
            date_creation=row["date_creation"] or "",
            date_echeance=row["date_echeance"] or "",
            statut=row["statut"] or "planifie",
            commentaire_cloture=row["commentaire_cloture"] or "",
            nom_responsable=row["nom_responsable"] or "",
            reference_incident=row["reference_incident"] or "",
            titre_risque=row["titre_risque"] or "",
        )
