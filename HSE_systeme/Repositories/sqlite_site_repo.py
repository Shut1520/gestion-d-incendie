from Models import SiteDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteSiteRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[SiteDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute("SELECT * FROM site ORDER BY nom").fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, site: SiteDTO) -> bool:
        with self._database.get_connection() as connection:
            if site.id_site:
                connection.execute(
                    """
                    UPDATE site SET nom=?, adresse=?, ville=?, pays=? WHERE id_site=?
                    """,
                    (site.nom, site.adresse, site.ville, site.pays, site.id_site),
                )
            else:
                connection.execute(
                    "INSERT INTO site (nom, adresse, ville, pays) VALUES (?, ?, ?, ?)",
                    (site.nom, site.adresse, site.ville, site.pays),
                )
            return True

    def delete(self, site_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM site WHERE id_site=?", (site_id,))
            return True

    @staticmethod
    def _map_row(row) -> SiteDTO:
        return SiteDTO(
            id_site=row["id_site"],
            nom=row["nom"],
            adresse=row["adresse"] or "",
            ville=row["ville"] or "",
            pays=row["pays"] or "",
        )
