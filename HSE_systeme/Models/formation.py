from dataclasses import dataclass
from typing import Optional


@dataclass
class FormationDTO:
    id_formation: Optional[int]
    theme: str
    date_formation: str
    formateur: str
    duree_jours: int
    validite_mois: int


@dataclass
class EmployeFormationDTO:
    id_employe: int
    id_formation: int
    statut: str
    nom_employe: str = ""
    theme_formation: str = ""
