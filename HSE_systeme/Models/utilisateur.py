from dataclasses import dataclass
from typing import Optional


@dataclass
class UtilisateurDTO:
    id_user: Optional[int]
    username: str
    mot_de_passe_hash: str
    id_employe: Optional[int]
    role: str
    nom_employe: str = ""
    prenom_employe: str = ""
