from enum import Enum


class GraviteIncident(str, Enum):
    FAIBLE = "faible"
    MOYENNE = "moyenne"
    ELEVEE = "elevee"
    CRITIQUE = "critique"


class StatutIncident(str, Enum):
    OUVERT = "ouvert"
    EN_COURS = "en_cours"
    FERME = "ferme"


class NiveauRisque(str, Enum):
    FAIBLE = "faible"
    MOYENNE = "moyenne"
    ELEVEE = "elevee"


class StatutAction(str, Enum):
    PLANIFIE = "planifie"
    EN_COURS = "en_cours"
    TERMINE = "termine"


class ResultatInspection(str, Enum):
    CONFORME = "conforme"
    NON_CONFORME = "non_conforme"
    A_VERIFIER = "a_verifier"


class RoleUtilisateur(str, Enum):
    OPERATEUR = "operateur"
    RESPONSABLE_HSE = "responsable_hse"
    SUPERVISEUR = "superviseur"
    INSPECTEUR = "inspecteur"
    AUDITEUR = "auditeur"
    ADMIN = "admin"
