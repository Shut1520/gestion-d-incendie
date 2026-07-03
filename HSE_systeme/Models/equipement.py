from dataclasses import dataclass
from typing import Optional


@dataclass
class EquipementDTO:
    id_equip: Optional[int]
    nom: str
    type_equip: str
    localisation: str
    id_site: Optional[int]
    nom_site: str = ""
