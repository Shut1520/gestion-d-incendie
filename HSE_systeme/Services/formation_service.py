from Models import EmployeFormationDTO, FormationDTO
from Services.protocols import IFormationRepository


class FormationService:
    def __init__(self, repository: IFormationRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[FormationDTO]:
        return self._repository.get_all()

    def verify_and_save(self, formation: FormationDTO) -> tuple[bool, str]:
        if not formation.theme.strip():
            return False, "Le thème est obligatoire."
        if formation.duree_jours <= 0:
            return False, "La durée doit être positive."
        self._repository.save(formation)
        return True, "Formation enregistrée."

    def inscrire_employe(self, inscription: EmployeFormationDTO) -> tuple[bool, str]:
        if inscription.id_employe <= 0 or inscription.id_formation <= 0:
            return False, "Employé et formation requis."
        if not inscription.statut.strip():
            inscription.statut = "inscrit"
        self._repository.inscrire(inscription)
        return True, "Inscription enregistrée."

    def list_inscriptions(self) -> list[EmployeFormationDTO]:
        return self._repository.get_inscriptions()

    def remove(self, formation_id: int) -> bool:
        return self._repository.delete(formation_id)
