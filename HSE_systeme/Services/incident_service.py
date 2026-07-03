from Models import IncidentDTO, VictimeDTO
from Models.enums import GraviteIncident, StatutIncident
from Services.protocols import IIncidentRepository, IVictimeRepository


class IncidentService:
    GRAVITE_SCORE = {
        GraviteIncident.FAIBLE.value: 1,
        GraviteIncident.MOYENNE.value: 2,
        GraviteIncident.ELEVEE.value: 3,
        GraviteIncident.CRITIQUE.value: 4,
    }

    def __init__(
        self,
        incident_repository: IIncidentRepository,
        victime_repository: IVictimeRepository,
    ) -> None:
        self._incident_repository = incident_repository
        self._victime_repository = victime_repository

    def retrieve_all(self) -> list[IncidentDTO]:
        return self._incident_repository.get_all()

    def verify_and_declare(self, incident: IncidentDTO) -> tuple[bool, str]:
        if not incident.description.strip():
            return False, "La description est obligatoire."
        if not incident.date_occurrence.strip():
            return False, "La date est obligatoire."
        if not incident.reference_code.strip():
            incident.reference_code = self._incident_repository.next_reference()
        if incident.gravite not in self.GRAVITE_SCORE:
            return False, "Gravité invalide."
        if incident.statut not in {item.value for item in StatutIncident}:
            incident.statut = StatutIncident.OUVERT.value
        self._incident_repository.save(incident)
        alert = ""
        if self.GRAVITE_SCORE[incident.gravite] >= 3:
            alert = " Alerte HSE : incident de gravité élevée ou critique."
        return True, f"Incident déclaré ({incident.reference_code}).{alert}"

    def update_status(self, incident: IncidentDTO, statut: str) -> tuple[bool, str]:
        if statut not in {item.value for item in StatutIncident}:
            return False, "Statut invalide."
        incident.statut = statut
        self._incident_repository.save(incident)
        return True, "Statut incident mis à jour."

    def add_victime(self, victime: VictimeDTO) -> tuple[bool, str]:
        if victime.id_incident is None:
            return False, "Incident requis."
        if not victime.nom.strip():
            return False, "Nom de la victime obligatoire."
        self._victime_repository.save(victime)
        return True, "Victime enregistrée."

    def list_victimes(self, incident_id: int) -> list[VictimeDTO]:
        return self._victime_repository.get_by_incident(incident_id)

    def next_reference(self) -> str:
        return self._incident_repository.next_reference()

    def remove(self, incident_id: int) -> bool:
        return self._incident_repository.delete(incident_id)
