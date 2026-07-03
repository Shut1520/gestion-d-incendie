from dataclasses import dataclass
from typing import Optional


@dataclass
class VictimeDTO:
    id_victime: Optional[int]
    nom: str
    prenom: str
    role: str
    contact: str
    id_incident: Optional[int]
