from Models import InspectionDTO, InspectionRisqueDTO
from Services.protocols import IInspectionRepository


class InspectionService:
    def __init__(self, repository: IInspectionRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[InspectionDTO]:
        return self._repository.get_all()

    def verify_and_save(self, inspection: InspectionDTO) -> tuple[bool, str]:
        if not inspection.date_inspection.strip():
            return False, "La date d'inspection est obligatoire."
        if inspection.id_site is None:
            return False, "Un site doit être sélectionné."
        self._repository.save(inspection)
        return True, "Inspection enregistrée."

    def link_risque(self, link: InspectionRisqueDTO) -> tuple[bool, str]:
        if link.id_inspection <= 0 or link.id_risque <= 0:
            return False, "Inspection et risque requis."
        self._repository.link_risque(link)
        return True, "Risque associé à l'inspection."

    def list_risques(self, inspection_id: int) -> list[InspectionRisqueDTO]:
        return self._repository.get_risques(inspection_id)

    def remove(self, inspection_id: int) -> bool:
        return self._repository.delete(inspection_id)
