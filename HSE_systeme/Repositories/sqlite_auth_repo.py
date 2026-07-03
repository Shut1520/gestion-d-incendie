from typing import Optional

from Models import UtilisateurDTO
from Repositories.sqlite_base import DatabaseManager
from Services.utils import hash_password


class SQLiteAuthRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def authenticate(self, username: str, password_hash: str) -> Optional[UtilisateurDTO]:
        with self._database.get_connection() as connection:
            row = connection.execute(
                """
                SELECT u.id_user, u.username, u.mot_de_passe_hash, u.id_employe, u.role,
                       e.nom AS nom_employe, e.prenom AS prenom_employe
                FROM utilisateur u
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                WHERE u.username = ? AND u.mot_de_passe_hash = ?
                """,
                (username, password_hash),
            ).fetchone()
            if row is None:
                return None
            return UtilisateurDTO(
                id_user=row["id_user"],
                username=row["username"],
                mot_de_passe_hash=row["mot_de_passe_hash"],
                id_employe=row["id_employe"],
                role=row["role"],
                nom_employe=row["nom_employe"] or "",
                prenom_employe=row["prenom_employe"] or "",
            )

    def get_all_users(self) -> list[UtilisateurDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT u.id_user, u.username, u.mot_de_passe_hash, u.id_employe, u.role,
                       e.nom AS nom_employe, e.prenom AS prenom_employe
                FROM utilisateur u
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                ORDER BY u.username
                """
            ).fetchall()
            return [
                UtilisateurDTO(
                    id_user=row["id_user"],
                    username=row["username"],
                    mot_de_passe_hash=row["mot_de_passe_hash"],
                    id_employe=row["id_employe"],
                    role=row["role"],
                    nom_employe=row["nom_employe"] or "",
                    prenom_employe=row["prenom_employe"] or "",
                )
                for row in rows
            ]

    def get_by_id(self, user_id: int) -> Optional[UtilisateurDTO]:
        with self._database.get_connection() as connection:
            row = connection.execute(
                """
                SELECT u.id_user, u.username, u.mot_de_passe_hash, u.id_employe, u.role,
                       e.nom AS nom_employe, e.prenom AS prenom_employe
                FROM utilisateur u
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                WHERE u.id_user = ?
                """,
                (user_id,),
            ).fetchone()
            if row is None:
                return None
            return UtilisateurDTO(
                id_user=row["id_user"],
                username=row["username"],
                mot_de_passe_hash=row["mot_de_passe_hash"],
                id_employe=row["id_employe"],
                role=row["role"],
                nom_employe=row["nom_employe"] or "",
                prenom_employe=row["prenom_employe"] or "",
            )

    def find_by_employe_id(self, employe_id: int) -> Optional[UtilisateurDTO]:
        with self._database.get_connection() as connection:
            row = connection.execute(
                """
                SELECT u.id_user, u.username, u.mot_de_passe_hash, u.id_employe, u.role,
                       e.nom AS nom_employe, e.prenom AS prenom_employe
                FROM utilisateur u
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                WHERE u.id_employe = ?
                """,
                (employe_id,),
            ).fetchone()
            if row is None:
                return None
            return UtilisateurDTO(
                id_user=row["id_user"],
                username=row["username"],
                mot_de_passe_hash=row["mot_de_passe_hash"],
                id_employe=row["id_employe"],
                role=row["role"],
                nom_employe=row["nom_employe"] or "",
                prenom_employe=row["prenom_employe"] or "",
            )

    def save_user(self, user: UtilisateurDTO) -> bool:
        with self._database.get_connection() as connection:
            if user.id_user:
                connection.execute(
                    """
                    UPDATE utilisateur
                    SET username=?, mot_de_passe_hash=?, id_employe=?, role=?
                    WHERE id_user=?
                    """,
                    (user.username, user.mot_de_passe_hash, user.id_employe, user.role, user.id_user),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO utilisateur (username, mot_de_passe_hash, id_employe, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (user.username, user.mot_de_passe_hash, user.id_employe, user.role),
                )
            return True

    def delete_user(self, user_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM utilisateur WHERE id_user=?", (user_id,))
            return True

    def count_admins(self) -> int:
        with self._database.get_connection() as connection:
            return connection.execute(
                "SELECT COUNT(*) FROM utilisateur WHERE role='admin'"
            ).fetchone()[0]

    def update_role(self, user_id: int, new_role: str) -> bool:
        with self._database.get_connection() as connection:
            connection.execute(
                "UPDATE utilisateur SET role=? WHERE id_user=?", (new_role, user_id)
            )
            return True
