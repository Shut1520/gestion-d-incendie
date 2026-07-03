from dataclasses import dataclass
from typing import Optional


@dataclass
class EmployeDTO:
    id_employe: Optional[int]
    nom: str
    prenom: str
    email: str
    telephone: str
    fonction: str
    departement: str
    sexe: str
    age: int
