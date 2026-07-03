from Models import EmployeFormationDTO, FormationDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteFormationRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[FormationDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute("SELECT * FROM formation ORDER BY date_formation DESC").fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, formation: FormationDTO) -> bool:
        with self._database.get_connection() as connection:
            if formation.id_formation:
                connection.execute(
                    """
                    UPDATE formation
                    SET theme=?, date_formation=?, formateur=?, duree_jours=?, validite_mois=?
                    WHERE id_formation=?
                    """,
                    (
                        formation.theme,
                        formation.date_formation,
                        formation.formateur,
                        formation.duree_jours,
                        formation.validite_mois,
                        formation.id_formation,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO formation (theme, date_formation, formateur, duree_jours, validite_mois)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        formation.theme,
                        formation.date_formation,
                        formation.formateur,
                        formation.duree_jours,
                        formation.validite_mois,
                    ),
                )
            return True

    def delete(self, formation_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM formation WHERE id_formation=?", (formation_id,))
            return True

    def get_inscriptions(self) -> list[EmployeFormationDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT ef.*, e.nom || ' ' || e.prenom AS nom_employe, f.theme AS theme_formation
                FROM employe_formation ef
                JOIN employe e ON e.id_employe = ef.id_employe
                JOIN formation f ON f.id_formation = ef.id_formation
                ORDER BY e.nom
                """
            ).fetchall()
            return [
                EmployeFormationDTO(
                    id_employe=row["id_employe"],
                    id_formation=row["id_formation"],
                    statut=row["statut"] or "",
                    nom_employe=row["nom_employe"] or "",
                    theme_formation=row["theme_formation"] or "",
                )
                for row in rows
            ]

    def inscrire(self, inscription: EmployeFormationDTO) -> bool:
        with self._database.get_connection() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO employe_formation (id_employe, id_formation, statut)
                VALUES (?, ?, ?)
                """,
                (inscription.id_employe, inscription.id_formation, inscription.statut),
            )
            return True

    @staticmethod
    def _map_row(row) -> FormationDTO:
        return FormationDTO(
            id_formation=row["id_formation"],
            theme=row["theme"] or "",
            date_formation=row["date_formation"] or "",
            formateur=row["formateur"] or "",
            duree_jours=row["duree_jours"] or 0,
            validite_mois=row["validite_mois"] or 0,
        )
