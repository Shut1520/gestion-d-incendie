from Models import EmployeDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteEmployeRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[EmployeDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM employe ORDER BY nom, prenom"
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, employe: EmployeDTO) -> bool:
        with self._database.get_connection() as connection:
            if employe.id_employe:
                connection.execute(
                    """
                    UPDATE employe
                    SET nom=?, prenom=?, email=?, telephone=?, fonction=?, departement=?, sexe=?, age=?
                    WHERE id_employe=?
                    """,
                    (
                        employe.nom,
                        employe.prenom,
                        employe.email,
                        employe.telephone,
                        employe.fonction,
                        employe.departement,
                        employe.sexe,
                        employe.age,
                        employe.id_employe,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO employe (nom, prenom, email, telephone, fonction, departement, sexe, age)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        employe.nom,
                        employe.prenom,
                        employe.email,
                        employe.telephone,
                        employe.fonction,
                        employe.departement,
                        employe.sexe,
                        employe.age,
                    ),
                )
            return True

    def delete(self, employe_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM employe WHERE id_employe=?", (employe_id,))
            return True

    @staticmethod
    def _map_row(row) -> EmployeDTO:
        return EmployeDTO(
            id_employe=row["id_employe"],
            nom=row["nom"],
            prenom=row["prenom"] or "",
            email=row["email"] or "",
            telephone=row["telephone"] or "",
            fonction=row["fonction"] or "",
            departement=row["departement"] or "",
            sexe=row["sexe"] or "",
            age=row["age"] or 0,
        )
