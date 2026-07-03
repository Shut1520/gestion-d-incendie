import flet as ft

from Views.components import UiComponents
from Views.login_view import LoginView
from Views.module_views import (
    ActionModuleView,
    DashboardView,
    EmployeModuleView,
    EquipementModuleView,
    FormationModuleView,
    IncidentModuleView,
    InspectionModuleView,
    MaintenanceModuleView,
    RapportModuleView,
    RisqueModuleView,
    SiteModuleView,
    UtilisateurModuleView,
)
from Views.service_container import ServiceContainer


class AppShell:
    NAV_ITEMS = [
        ("dashboard", "Tableau de bord", ft.Icons.DASHBOARD),
        ("incidents", "Incidents", ft.Icons.REPORT),
        ("actions", "Actions", ft.Icons.BUILD),
        ("risques", "Risques", ft.Icons.WARNING),
        ("inspections", "Inspections", ft.Icons.FACT_CHECK),
        ("employes", "Employés", ft.Icons.PEOPLE),
        ("sites", "Sites", ft.Icons.LOCATION_ON),
        ("equipements", "Équipements", ft.Icons.PRECISION_MANUFACTURING),
        ("maintenances", "Maintenances", ft.Icons.HANDYMAN),
        ("formations", "Formations", ft.Icons.SCHOOL),
        ("rapports", "Rapports", ft.Icons.ANALYTICS),
        ("utilisateurs", "Utilisateurs", ft.Icons.ACCOUNT_CIRCLE),
    ]

    ROLE_ACCESS = {
        "dashboard": {"operateur", "responsable_hse", "superviseur", "inspecteur", "auditeur", "admin"},
        "incidents": {"operateur", "responsable_hse", "superviseur", "admin"},
        "actions": {"responsable_hse", "superviseur", "admin"},
        "risques": {"responsable_hse", "inspecteur", "admin"},
        "inspections": {"inspecteur", "responsable_hse", "admin"},
        "employes": {"admin", "responsable_hse"},
        "sites": {"admin", "responsable_hse"},
        "equipements": {"admin", "responsable_hse"},
        "maintenances": {"admin", "responsable_hse"},
        "formations": {"admin", "responsable_hse"},
        "rapports": {"auditeur", "responsable_hse", "admin"},
        "utilisateurs": {"admin"},
    }

    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._content = ft.Container(expand=True, padding=20, bgcolor=ft.Colors.WHITE)
        self._allowed_items: list[tuple[str, str, str]] = []
        self._selected_index = 0
        self._views: dict[str, ft.Control] = {}

    def show_login(self) -> None:
        login = LoginView(self._page, self._services, self.show_main)
        self._page.controls.clear()
        self._page.add(
            ft.Container(
                content=login.build(),
                alignment=ft.Alignment.CENTER,
                expand=True,
                bgcolor=UiComponents.BG,
            )
        )
        self._page.update()

    def show_main(self) -> None:
        self._allowed_items = self._compute_allowed_items()
        self._selected_index = 0
        self._views = self._build_views()
        self._page.controls.clear()
        rail = ft.NavigationRail(
            selected_index=self._selected_index,
            on_change=self._on_nav_change,
            destinations=[
                ft.NavigationRailDestination(icon=icon, label=label)
                for _, label, icon in self._allowed_items
            ],
            bgcolor=ft.Colors.WHITE,
            extended=True,
        )
        user = self._services.auth.current_user
        header = ft.Row(
            [
                ft.Text("HSE Système", size=20, weight=ft.FontWeight.BOLD, color=UiComponents.PRIMARY),
                ft.Container(expand=True),
                ft.Text(f"{user.username} ({user.role})" if user else ""),
                ft.IconButton(ft.Icons.REFRESH, tooltip="Rafraîchir", on_click=self._refresh_current_view),
                ft.TextButton("Déconnexion", on_click=self._logout),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        self._page.add(
            ft.Container(
                content=ft.Column([header, ft.Divider(height=1), ft.Row([rail, self._content], expand=True)]),
                expand=True,
                padding=10,
                bgcolor=UiComponents.BG,
            )
        )
        self._render_current_view()
        self._page.update()

    def _compute_allowed_items(self) -> list[tuple[str, str, str]]:
        user = self._services.auth.current_user
        role = user.role if user else ""
        if role == "admin":
            return self.NAV_ITEMS
        return [
            item for item in self.NAV_ITEMS if role in self.ROLE_ACCESS.get(item[0], set())
        ]

    def _build_views(self) -> dict[str, ft.Control]:
        return {
            "dashboard": DashboardView(self._services).build(),
            "incidents": IncidentModuleView(self._page, self._services).build(),
            "actions": ActionModuleView(self._page, self._services).build(),
            "risques": RisqueModuleView(self._page, self._services).build(),
            "inspections": InspectionModuleView(self._page, self._services).build(),
            "employes": EmployeModuleView(self._page, self._services).build(),
            "sites": SiteModuleView(self._page, self._services).build(),
            "equipements": EquipementModuleView(self._page, self._services).build(),
            "maintenances": MaintenanceModuleView(self._page, self._services).build(),
            "formations": FormationModuleView(self._page, self._services).build(),
            "rapports": RapportModuleView(self._page, self._services).build(),
            "utilisateurs": UtilisateurModuleView(self._page, self._services).build(),
        }

    def _build_view(self, key: str) -> ft.Control:
        builders = {
            "dashboard": lambda: DashboardView(self._services).build(),
            "incidents": lambda: IncidentModuleView(self._page, self._services).build(),
            "actions": lambda: ActionModuleView(self._page, self._services).build(),
            "risques": lambda: RisqueModuleView(self._page, self._services).build(),
            "inspections": lambda: InspectionModuleView(self._page, self._services).build(),
            "employes": lambda: EmployeModuleView(self._page, self._services).build(),
            "sites": lambda: SiteModuleView(self._page, self._services).build(),
            "equipements": lambda: EquipementModuleView(self._page, self._services).build(),
            "maintenances": lambda: MaintenanceModuleView(self._page, self._services).build(),
            "formations": lambda: FormationModuleView(self._page, self._services).build(),
            "rapports": lambda: RapportModuleView(self._page, self._services).build(),
            "utilisateurs": lambda: UtilisateurModuleView(self._page, self._services).build(),
        }
        return builders[key]()

    def _render_current_view(self) -> None:
        key = self._allowed_items[self._selected_index][0]
        self._views[key] = self._build_view(key)
        self._content.content = self._views[key]

    def _refresh_current_view(self, _event=None) -> None:
        self._render_current_view()
        self._page.update()

    def _on_nav_change(self, event) -> None:
        self._selected_index = event.control.selected_index
        self._render_current_view()
        self._page.update()

    def _logout(self, _event) -> None:
        self._services.auth.logout()
        self.show_login()
