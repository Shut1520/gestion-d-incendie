from dataclasses import dataclass
from typing import Optional


@dataclass
class InspectionDTO:
    id_inspection: Optional[int]
    date_inspection: str
    id_inspecteur: Optional[int]
    id_site: Optional[int]
    resultat: str
    rapport: str
    nom_inspecteur: str = ""
    nom_site: str = ""


@dataclass
class InspectionRisqueDTO:
    id_inspection: int
    id_risque: int
    resultat: str
    titre_risque: str = ""
