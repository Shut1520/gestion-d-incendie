from Models import ActionCorrectiveDTO
from Models.enums import StatutAction
from Services.protocols import IActionCorrectiveRepository


class ActionCorrectiveService:
    def __init__(self, repository: IActionCorrectiveRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[ActionCorrectiveDTO]:
        return self._repository.get_all()

    def verify_and_create(self, action: ActionCorrectiveDTO) -> tuple[bool, str]:
        if not action.description.strip():
            return False, "La description est obligatoire."
        if action.id_incident is None and action.id_risque is None:
            return False, "L'action doit être liée à un incident ou un risque."
        if action.responsable_id is None:
            return False, "Un responsable doit être assigné."
        if not action.date_echeance.strip():
            return False, "La date d'échéance est obligatoire."
        action.statut = StatutAction.PLANIFIE.value
        self._repository.save(action)
        return True, "Action corrective créée."

    def update_status(self, action: ActionCorrectiveDTO, statut: str) -> tuple[bool, str]:
        if statut not in {item.value for item in StatutAction}:
            return False, "Statut invalide."
        action.statut = statut
        self._repository.save(action)
        return True, "Statut de l'action mis à jour."

    def close_action(self, action: ActionCorrectiveDTO, commentaire: str) -> tuple[bool, str]:
        if not commentaire.strip():
            return False, "Un commentaire de clôture est requis."
        action.statut = StatutAction.TERMINE.value
        action.commentaire_cloture = commentaire
        self._repository.save(action)
        return True, "Action corrective clôturée."

    def remove(self, action_id: int) -> bool:
        return self._repository.delete(action_id)
