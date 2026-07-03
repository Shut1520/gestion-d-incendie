from Models import MaintenanceDTO
from Services.protocols import IMaintenanceRepository


class MaintenanceService:
    def __init__(self, repository: IMaintenanceRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[MaintenanceDTO]:
        return self._repository.get_all()

    def verify_and_save(self, maintenance: MaintenanceDTO) -> tuple[bool, str]:
        if maintenance.id_equip is None:
            return False, "Un équipement doit être sélectionné."
        if not maintenance.date_maintenance.strip():
            return False, "La date de maintenance est obligatoire."
        self._repository.save(maintenance)
        return True, "Maintenance enregistrée."

    def remove(self, maintenance_id: int) -> bool:
        return self._repository.delete(maintenance_id)
