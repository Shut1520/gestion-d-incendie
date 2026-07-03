from dataclasses import dataclass


@dataclass
class RapportHseDTO:
    total_incidents: int
    incidents_ouverts: int
    incidents_critiques: int
    total_risques: int
    risques_eleves: int
    actions_en_cours: int
    actions_terminees: int
    inspections_non_conformes: int
    formations_actives: int
