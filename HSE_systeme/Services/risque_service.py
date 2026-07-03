from Models import RisqueDTO
from Services.protocols import IRisqueRepository


class RisqueService:
    PROBABILITE_SCORE = {"faible": 1, "moyenne": 2, "elevee": 3}
    GRAVITE_SCORE = {"faible": 1, "moyenne": 2, "elevee": 3}

    def __init__(self, repository: IRisqueRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[RisqueDTO]:
        return self._repository.get_all()

    def compute_niveau(self, probabilite: str, gravite: str) -> int:
        return self.PROBABILITE_SCORE.get(probabilite, 1) * self.GRAVITE_SCORE.get(gravite, 1)

    def verify_and_save(self, risque: RisqueDTO) -> tuple[bool, str]:
        if not risque.titre.strip():
            return False, "Le titre du risque est obligatoire."
        risque.niveau_risque = self.compute_niveau(risque.probabilite, risque.gravite)
        self._repository.save(risque)
        return True, f"Risque enregistré (niveau {risque.niveau_risque})."

    def remove(self, risque_id: int) -> bool:
        return self._repository.delete(risque_id)
