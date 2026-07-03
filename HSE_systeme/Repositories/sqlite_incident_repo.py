from Models import IncidentDTO, VictimeDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteIncidentRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_all(self) -> list[IncidentDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT i.*,
                       COALESCE(e.nom || ' ' || e.prenom, u.username) AS nom_declarant,
                       eq.nom AS nom_equipement
                FROM incident i
                LEFT JOIN utilisateur u ON u.id_user = i.id_declarant
                LEFT JOIN employe e ON e.id_employe = u.id_employe
                LEFT JOIN equipement eq ON eq.id_equip = i.id_equip
                ORDER BY i.date_occurrence DESC, i.id_incident DESC
                """
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, incident: IncidentDTO) -> bool:
        with self._database.get_connection() as connection:
            if incident.id_incident:
                connection.execute(
                    """
                    UPDATE incident
                    SET reference_code=?, date_occurrence=?, heure_occurrence=?, type_incident=?,
                        description=?, lieu=?, gravite=?, statut=?, id_declarant=?, id_equip=?
                    WHERE id_incident=?
                    """,
                    (
                        incident.reference_code,
                        incident.date_occurrence,
                        incident.heure_occurrence,
                        incident.type_incident,
                        incident.description,
                        incident.lieu,
                        incident.gravite,
                        incident.statut,
                        incident.id_declarant,
                        incident.id_equip,
                        incident.id_incident,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO incident (
                        reference_code, date_occurrence, heure_occurrence, type_incident,
                        description, lieu, gravite, statut, id_declarant, id_equip
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        incident.reference_code,
                        incident.date_occurrence,
                        incident.heure_occurrence,
                        incident.type_incident,
                        incident.description,
                        incident.lieu,
                        incident.gravite,
                        incident.statut,
                        incident.id_declarant,
                        incident.id_equip,
                    ),
                )
            return True

    def delete(self, incident_id: int) -> bool:
        with self._database.get_connection() as connection:
            connection.execute("DELETE FROM incident WHERE id_incident=?", (incident_id,))
            return True

    def next_reference(self) -> str:
        return self._database.next_incident_reference()

    @staticmethod
    def _map_row(row) -> IncidentDTO:
        return IncidentDTO(
            id_incident=row["id_incident"],
            reference_code=row["reference_code"] or "",
            date_occurrence=row["date_occurrence"] or "",
            heure_occurrence=row["heure_occurrence"] or "",
            type_incident=row["type_incident"] or "",
            description=row["description"] or "",
            lieu=row["lieu"] or "",
            gravite=row["gravite"] or "moyenne",
            statut=row["statut"] or "ouvert",
            id_declarant=row["id_declarant"],
            id_equip=row["id_equip"],
            nom_declarant=row["nom_declarant"] or "",
            nom_equipement=row["nom_equipement"] or "",
        )


class SQLiteVictimeRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def get_by_incident(self, incident_id: int) -> list[VictimeDTO]:
        with self._database.get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM victime WHERE id_incident=? ORDER BY nom",
                (incident_id,),
            ).fetchall()
            return [self._map_row(row) for row in rows]

    def save(self, victime: VictimeDTO) -> bool:
        with self._database.get_connection() as connection:
            if victime.id_victime:
                connection.execute(
                    """
                    UPDATE victime SET nom=?, prenom=?, role=?, contact=?, id_incident=?
                    WHERE id_victime=?
                    """,
                    (
                        victime.nom,
                        victime.prenom,
                        victime.role,
                        victime.contact,
                        victime.id_incident,
                        victime.id_victime,
                    ),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO victime (nom, prenom, role, contact, id_incident)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        victime.nom,
                        victime.prenom,
                        victime.role,
                        victime.contact,
                        victime.id_incident,
                    ),
                )
            return True

    @staticmethod
    def _map_row(row) -> VictimeDTO:
        return VictimeDTO(
            id_victime=row["id_victime"],
            nom=row["nom"],
            prenom=row["prenom"] or "",
            role=row["role"] or "",
            contact=row["contact"] or "",
            id_incident=row["id_incident"],
        )
