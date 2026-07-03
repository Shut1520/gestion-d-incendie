from dataclasses import dataclass
from typing import Optional


@dataclass
class IncidentDTO:
    id_incident: Optional[int]
    reference_code: str
    date_occurrence: str
    heure_occurrence: str
    type_incident: str
    description: str
    lieu: str
    gravite: str
    statut: str
    id_declarant: Optional[int]
    id_equip: Optional[int]
    nom_declarant: str = ""
    nom_equipement: str = ""
