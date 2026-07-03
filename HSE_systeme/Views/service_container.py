from dataclasses import dataclass

from Services import (
    ActionCorrectiveService,
    AuthService,
    EmployeService,
    EquipementService,
    FormationService,
    IncidentService,
    InspectionService,
    MaintenanceService,
    PieceJointeService,
    RapportService,
    RisqueService,
    SiteService,
)


@dataclass
class ServiceContainer:
    auth: AuthService
    employe: EmployeService
    site: SiteService
    equipement: EquipementService
    incident: IncidentService
    risque: RisqueService
    inspection: InspectionService
    action: ActionCorrectiveService
    formation: FormationService
    maintenance: MaintenanceService
    piece_jointe: PieceJointeService
    rapport: RapportService
