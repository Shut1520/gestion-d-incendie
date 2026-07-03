from typing import Optional

from Models import EmployeDTO
from Services.protocols import IAuthRepository, IEmployeRepository


class EmployeService:
    def __init__(self, repository: IEmployeRepository, auth_repository: IAuthRepository) -> None:
        self._repository = repository
        self._auth_repository = auth_repository

    def retrieve_all(self) -> list[EmployeDTO]:
        return self._repository.get_all()

    def verify_and_save(self, employe: EmployeDTO) -> tuple[bool, str]:
        if not employe.nom.strip():
            return False, "Le nom est obligatoire."
        if employe.age < 18 or employe.age > 70:
            return False, "L'âge doit être compris entre 18 et 70."
        self._repository.save(employe)
        return True, "Employé enregistré."

    def remove(self, employe_id: int) -> bool:
        user = self._auth_repository.find_by_employe_id(employe_id)
        if user and user.id_user:
            self._auth_repository.delete_user(user.id_user)
        return self._repository.delete(employe_id)
