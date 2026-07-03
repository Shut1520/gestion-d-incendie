from Models import SiteDTO
from Services.protocols import ISiteRepository


class SiteService:
    def __init__(self, repository: ISiteRepository) -> None:
        self._repository = repository

    def retrieve_all(self) -> list[SiteDTO]:
        return self._repository.get_all()

    def verify_and_save(self, site: SiteDTO) -> tuple[bool, str]:
        if not site.nom.strip():
            return False, "Le nom du site est obligatoire."
        self._repository.save(site)
        return True, "Site enregistré."

    def remove(self, site_id: int) -> bool:
        return self._repository.delete(site_id)
