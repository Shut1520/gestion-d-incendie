from dataclasses import dataclass
from typing import Optional


@dataclass
class SiteDTO:
    id_site: Optional[int]
    nom: str
    adresse: str
    ville: str
    pays: str
