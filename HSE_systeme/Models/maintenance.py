from dataclasses import dataclass
from typing import Optional


@dataclass
class MaintenanceDTO:
    id_maintenance: Optional[int]
    id_equip: Optional[int]
    date_maintenance: str
    type_maintenance: str
    technicien_id: Optional[int]
    notes: str
    nom_equipement: str = ""
    nom_technicien: str = ""
