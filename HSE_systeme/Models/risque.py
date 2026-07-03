from dataclasses import dataclass
from typing import Optional


@dataclass
class RisqueDTO:
    id_risque: Optional[int]
    categorie: str
    titre: str
    description: str
    probabilite: str
    gravite: str
    niveau_risque: int
    detecte_par: Optional[int]
    date_detection: str
    nom_detecteur: str = ""
