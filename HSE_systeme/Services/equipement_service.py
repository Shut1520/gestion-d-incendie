from Models import EquipementDTO
from Services.protocols import IEquipementRepository


class EquipementService:
    def __init__(self, repository: IEquipementRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[EquipementDTO]:
        return self._repository.get_all()

    def verify_and_save(self, equipement: EquipementDTO) -> tuple[bool, str]:
        if not equipement.nom.strip():
            return False, "Le nom de l'équipement est obligatoire."
        if equipement.id_site is None:
            return False, "Un site doit être sélectionné."
        self._repository.save(equipement)
        return True, "Équipement enregistré."

    def remove(self, equipement_id: int) -> bool:
        return self._repository.delete(equipement_id)
