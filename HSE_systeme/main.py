from pathlib import Path

import flet as ft

from Repositories import (
    DatabaseManager,
    SQLiteActionCorrectiveRepository,
    SQLiteAuthRepository,
    SQLiteEmployeRepository,
    SQLiteEquipementRepository,
    SQLiteFormationRepository,
    SQLiteIncidentRepository,
    SQLiteInspectionRepository,
    SQLiteMaintenanceRepository,
    SQLitePieceJointeRepository,
    SQLiteRapportRepository,
    SQLiteRisqueRepository,
    SQLiteSiteRepository,
    SQLiteVictimeRepository,
)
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
from Views import AppShell
from Views.service_container import ServiceContainer


class ApplicationBootstrap:
    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir
        self._database_path = str(base_dir / "database.db")
        self._upload_dir = str(base_dir / "uploads")
        self._export_dir = str(base_dir / "exports")

    def build_services(self) -> ServiceContainer:
        database = DatabaseManager(self._database_path)
        auth_repository = SQLiteAuthRepository(database)
        employe_repository = SQLiteEmployeRepository(database)
        site_repository = SQLiteSiteRepository(database)
        equipement_repository = SQLiteEquipementRepository(database)
        incident_repository = SQLiteIncidentRepository(database)
        victime_repository = SQLiteVictimeRepository(database)
        risque_repository = SQLiteRisqueRepository(database)
        inspection_repository = SQLiteInspectionRepository(database)
        action_repository = SQLiteActionCorrectiveRepository(database)
        formation_repository = SQLiteFormationRepository(database)
        maintenance_repository = SQLiteMaintenanceRepository(database)
        piece_jointe_repository = SQLitePieceJointeRepository(database)
        rapport_repository = SQLiteRapportRepository(database)

        auth_service = AuthService(auth_repository)
        return ServiceContainer(
            auth=auth_service,
            employe=EmployeService(employe_repository, auth_repository),
            site=SiteService(site_repository),
            equipement=EquipementService(equipement_repository),
            incident=IncidentService(incident_repository, victime_repository),
            risque=RisqueService(risque_repository),
            inspection=InspectionService(inspection_repository),
            action=ActionCorrectiveService(action_repository),
            formation=FormationService(formation_repository),
            maintenance=MaintenanceService(maintenance_repository),
            piece_jointe=PieceJointeService(piece_jointe_repository, self._upload_dir),
            rapport=RapportService(rapport_repository, self._export_dir),
        )


def app_main(page: ft.Page) -> None:
    page.title = "HSE Système"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.min_width = 1100
    page.window.min_height = 700
    page.padding = 0

    bootstrap = ApplicationBootstrap(Path(__file__).resolve().parent)
    services = bootstrap.build_services()
    app_shell = AppShell(page, services)
    app_shell.show_login()


if __name__ == "__main__":
    ft.run(app_main)
