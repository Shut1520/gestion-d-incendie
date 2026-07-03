from Models import RapportHseDTO
from Repositories.sqlite_base import DatabaseManager


class SQLiteRapportRepository:
    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def build_summary(self) -> RapportHseDTO:
        with self._database.get_connection() as connection:
            total_incidents = connection.execute("SELECT COUNT(*) FROM incident").fetchone()[0]
            incidents_ouverts = connection.execute(
                "SELECT COUNT(*) FROM incident WHERE statut != 'ferme'"
            ).fetchone()[0]
            incidents_critiques = connection.execute(
                "SELECT COUNT(*) FROM incident WHERE gravite = 'critique'"
            ).fetchone()[0]
            total_risques = connection.execute("SELECT COUNT(*) FROM risque").fetchone()[0]
            risques_eleves = connection.execute(
                "SELECT COUNT(*) FROM risque WHERE niveau_risque >= 6"
            ).fetchone()[0]
            actions_en_cours = connection.execute(
                "SELECT COUNT(*) FROM action_corrective WHERE statut != 'termine'"
            ).fetchone()[0]
            actions_terminees = connection.execute(
                "SELECT COUNT(*) FROM action_corrective WHERE statut = 'termine'"
            ).fetchone()[0]
            inspections_non_conformes = connection.execute(
                "SELECT COUNT(*) FROM inspection WHERE resultat = 'non_conforme'"
            ).fetchone()[0]
            formations_actives = connection.execute(
                "SELECT COUNT(*) FROM employe_formation WHERE statut = 'validé'"
            ).fetchone()[0]
            return RapportHseDTO(
                total_incidents=total_incidents,
                incidents_ouverts=incidents_ouverts,
                incidents_critiques=incidents_critiques,
                total_risques=total_risques,
                risques_eleves=risques_eleves,
                actions_en_cours=actions_en_cours,
                actions_terminees=actions_terminees,
                inspections_non_conformes=inspections_non_conformes,
                formations_actives=formations_actives,
            )

    def export_text(self) -> str:
        summary = self.build_summary()
        return (
            "RAPPORT HSE - HSE Système\n"
            "========================\n"
            f"Incidents totaux : {summary.total_incidents}\n"
            f"Incidents ouverts : {summary.incidents_ouverts}\n"
            f"Incidents critiques : {summary.incidents_critiques}\n"
            f"Risques identifiés : {summary.total_risques}\n"
            f"Risques élevés (>=6) : {summary.risques_eleves}\n"
            f"Actions en cours : {summary.actions_en_cours}\n"
            f"Actions terminées : {summary.actions_terminees}\n"
            f"Inspections non conformes : {summary.inspections_non_conformes}\n"
            f"Formations actives : {summary.formations_actives}\n"
        )
