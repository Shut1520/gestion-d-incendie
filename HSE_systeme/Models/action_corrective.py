from dataclasses import dataclass
from typing import Optional


@dataclass
class ActionCorrectiveDTO:
    id_action: Optional[int]
    id_incident: Optional[int]
    id_risque: Optional[int]
    description: str
    responsable_id: Optional[int]
    date_creation: str
    date_echeance: str
    statut: str
    commentaire_cloture: str
    nom_responsable: str = ""
    reference_incident: str = ""
    titre_risque: str = ""
