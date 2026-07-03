import os
from typing import Callable

import flet as ft

from Models import (
    ActionCorrectiveDTO,
    EmployeDTO,
    EmployeFormationDTO,
    EquipementDTO,
    FormationDTO,
    IncidentDTO,
    InspectionDTO,
    InspectionRisqueDTO,
    MaintenanceDTO,
    PieceJointeDTO,
    RisqueDTO,
    SiteDTO,
    UtilisateurDTO,
    VictimeDTO,
)
from Views.components import UiComponents
from Views.service_container import ServiceContainer


class DashboardView:
    def __init__(self, services: ServiceContainer) -> None:
        self._services = services
        self._content = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO)

    def build(self) -> ft.Control:
        summary = self._services.rapport.build_summary()
        cards = ft.Row(
            wrap=True,
            spacing=12,
            controls=[
                self._metric_card("Incidents", str(summary.total_incidents)),
                self._metric_card("Ouverts", str(summary.incidents_ouverts)),
                self._metric_card("Critiques", str(summary.incidents_critiques)),
                self._metric_card("Risques", str(summary.total_risques)),
                self._metric_card("Actions en cours", str(summary.actions_en_cours)),
                self._metric_card("Formations actives", str(summary.formations_actives)),
            ],
        )
        user = self._services.auth.current_user
        welcome = ft.Text(
            f"Bienvenue {user.prenom_employe} {user.nom_employe} — rôle : {user.role}",
            size=16,
        )
        self._content.controls = [
            UiComponents.section_title("Tableau de bord HSE"),
            welcome,
            cards,
            ft.Text(
                "Utilisez le menu latéral pour gérer incidents, risques, inspections, "
                "formations, équipements et rapports.",
                color=ft.Colors.GREY_700,
            ),
        ]
        return self._content

    @staticmethod
    def _metric_card(title: str, value: str) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                [ft.Text(title, size=14), ft.Text(value, size=28, weight=ft.FontWeight.BOLD)],
                spacing=4,
            ),
            width=180,
            padding=16,
            bgcolor=ft.Colors.WHITE,
            border_radius=12,
            border=ft.Border.all(width=1, color=ft.Colors.GREY_200),
        )


class IncidentModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._reference = UiComponents.text_field("Référence", self._services.incident.next_reference())
        self._date = UiComponents.text_field("Date (AAAA-MM-JJ)")
        self._heure = UiComponents.text_field("Heure (HH:MM:SS)")
        self._type = UiComponents.text_field("Type")
        self._description = UiComponents.text_field("Description", multiline=True)
        self._lieu = UiComponents.text_field("Lieu")
        self._gravite = UiComponents.dropdown("Gravité", ["faible", "moyenne", "elevee", "critique"], "moyenne")
        self._equipements = UiComponents.dropdown("Équipement", [])
        self._victime_nom = UiComponents.text_field("Victime - Nom")
        self._victime_prenom = UiComponents.text_field("Victime - Prénom")
        self._selected_incident_id: int | None = None
        self._editing_id: int | None = None
        self._file_picker = None
        self._details_panel = None
        self._cancel_button = ft.TextButton("Annuler", on_click=self._cancel_edit, visible=False)
        self._date_picker = ft.DatePicker(on_change=self._on_date_selected)
        self._date_btn = ft.Container(
            content=ft.Icon(ft.Icons.CALENDAR_MONTH),
            tooltip="Choisir une date",
            on_click=self._show_date_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )
        self._time_picker = ft.TimePicker(on_change=self._on_time_selected)
        self._time_btn = ft.Container(
            content=ft.Icon(ft.Icons.ACCESS_TIME),
            tooltip="Choisir une heure",
            on_click=self._show_time_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )

    def build(self) -> ft.Control:
        self._refresh_equipements()
        self._refresh_table()
        self._setup_file_picker()
        if self._date_picker not in self._page.overlay:
            self._page.overlay.append(self._date_picker)
        if self._time_picker not in self._page.overlay:
            self._page.overlay.append(self._time_picker)

        # Formulaire de déclaration
        decl_form = ft.Column(
            [
                ft.Row(
                    [
                        ft.Column(
                            [
                                self._reference,
                                ft.Row([self._date, self._date_btn], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                                ft.Row([self._heure, self._time_btn], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                                self._type,
                                self._lieu,
                                self._gravite,
                                self._equipements,
                            ],
                            expand=True,
                        ),
                        self._description,
                    ],
                ),
                ft.Row(
                    [
                        UiComponents.primary_button("Enregistrer incident", self._save_incident),
                        self._cancel_button,
                    ],
                    spacing=12,
                ),
            ],
            spacing=12,
        )

        # Panneau de détails dynamique (droite)
        self._details_panel = ft.Container(
            padding=16,
            bgcolor=ft.Colors.WHITE,
            border_radius=12,
            border=ft.Border.all(width=1, color=ft.Colors.GREY_200),
            expand=True,
        )
        self._refresh_details_panel()

        # Layout de consultation (liste gauche, détails droite)
        consult_layout = ft.Row(
            [
                ft.Container(content=self._table_container, expand=3),
                ft.VerticalDivider(width=1),
                ft.Container(content=self._details_panel, expand=2),
            ],
            expand=True,
        )

        tabs = ft.Tabs(
            length=2,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(
                        tabs=[
                            ft.Tab(label="Déclarer un incident"),
                            ft.Tab(label="Liste & Détails"),
                        ]
                    ),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            decl_form,
                            consult_layout,
                        ],
                    ),
                ],
            ),
        )

        return ft.Column(
            [
                UiComponents.section_title("Incidents"),
                tabs,
            ],
            expand=True,
            spacing=12,
        )

    def _setup_file_picker(self) -> None:
        self._file_picker = ft.FilePicker()

    def _trigger_upload(self, _event) -> None:
        if self._selected_incident_id is None:
            UiComponents.snack(self._page, "Sélectionnez d'abord un incident.", False)
            return
        self._page.run_task(self._pick_file_async)

    async def _pick_file_async(self) -> None:
        try:
            files = await self._file_picker.pick_files(
                allow_multiple=False,
                dialog_title="Choisir une pièce jointe",
            )
            if not files:
                return
            file = files[0]
            path = file.path or file.name
            if not path:
                UiComponents.snack(self._page, "Impossible de lire le chemin du fichier.", False)
                return
            try:
                with open(path, "rb") as f:
                    content = f.read()
                user = self._services.auth.current_user
                user_id = user.id_user if user else None
                if not user_id:
                    UiComponents.snack(self._page, "Utilisateur non connecté.", False)
                    return
                success, message = self._services.piece_jointe.register_file(
                    filename=file.name,
                    content=content,
                    incident_id=self._selected_incident_id,
                    uploaded_by=user_id,
                )
                UiComponents.snack(self._page, message, success)
                if success:
                    self._refresh_details_panel()
                    self._page.update()
            except Exception as ex:
                UiComponents.snack(self._page, f"Erreur lors de l'import : {str(ex)}", False)
        except Exception as ex:
            UiComponents.snack(self._page, f"Erreur du sélecteur de fichier : {str(ex)}", False)

    def _open_attachment(self, storage_path: str) -> None:
        try:
            if os.path.exists(storage_path):
                os.startfile(storage_path)
            else:
                UiComponents.snack(self._page, f"Fichier introuvable : {storage_path}", False)
        except Exception as ex:
            UiComponents.snack(self._page, f"Impossible d'ouvrir le fichier : {str(ex)}", False)

    def _refresh_equipements(self) -> None:
        options = self._services.equipement.retrieve_all()
        self._equipements.options = [
            ft.dropdown.Option(key=str(item.id_equip), text=item.nom) for item in options
        ]
        if options:
            self._equipements.value = str(options[0].id_equip)

    def _refresh_table(self) -> None:
        incidents = self._services.incident.retrieve_all()
        
        def make_on_select(inc_id: int):
            return lambda e: self._on_row_selected(inc_id)

        rows = [
            [
                item.reference_code,
                item.date_occurrence,
                item.gravite,
                item.statut,
                item.lieu,
                item.nom_declarant,
            ]
            for item in incidents
        ]
        
        row_ids = [item.id_incident for item in incidents]

        self._table_container.controls = [
            UiComponents.data_table(
                ["Référence", "Date", "Gravité", "Statut", "Lieu", "Déclarant"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_incident,
                on_delete=self._delete_incident,
            )
        ]

        if incidents and (
            self._selected_incident_id is None
            or not any(i.id_incident == self._selected_incident_id for i in incidents)
        ):
            self._selected_incident_id = incidents[0].id_incident

    def _on_row_selected(self, incident_id: int) -> None:
        self._selected_incident_id = incident_id
        self._refresh_table()
        self._refresh_details_panel()
        self._page.update()

    def _refresh_details_panel(self) -> None:
        if self._selected_incident_id is None:
            self._details_panel.content = ft.Container(
                content=ft.Text(
                    "Sélectionnez un incident pour voir les détails.", italic=True, color=ft.Colors.GREY_600
                ),
                alignment=ft.alignment.Alignment(0, 0),
                expand=True,
            )
            return

        incidents = self._services.incident.retrieve_all()
        incident = next((i for i in incidents if i.id_incident == self._selected_incident_id), None)
        if not incident:
            self._details_panel.content = ft.Container(
                content=ft.Text("Incident introuvable.", italic=True, color=ft.Colors.GREY_600),
                alignment=ft.alignment.Alignment(0, 0),
                expand=True,
            )
            return

        victimes = self._services.incident.list_victimes(self._selected_incident_id)
        pieces = self._services.piece_jointe.list_by_incident(self._selected_incident_id)

        # Liste des victimes
        victimes_controls = []
        if victimes:
            for v in victimes:
                victimes_controls.append(
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.PERSON, color=UiComponents.PRIMARY, size=18),
                            ft.Text(f"{v.prenom} {v.nom}", size=14, weight=ft.FontWeight.W_500),
                            ft.Text(f"({v.role})", size=12, color=ft.Colors.GREY_600, italic=True),
                        ],
                        spacing=8,
                    )
                )
        else:
            victimes_controls.append(
                ft.Text("Aucune victime enregistrée.", italic=True, size=13, color=ft.Colors.GREY_500)
            )

        # Liste des pièces jointes
        pieces_controls = []
        if pieces:
            for p in pieces:

                def make_open_callback(path=p.storage_path):
                    return lambda _: self._open_attachment(path)

                pieces_controls.append(
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.ATTACH_FILE, color=UiComponents.SECONDARY, size=18),
                            ft.Text(p.filename, size=13, expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ft.IconButton(
                                icon=ft.Icons.OPEN_IN_NEW,
                                icon_size=16,
                                tooltip="Ouvrir le fichier",
                                on_click=make_open_callback(),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        spacing=8,
                    )
                )
        else:
            pieces_controls.append(
                ft.Text("Aucune pièce jointe.", italic=True, size=13, color=ft.Colors.GREY_500)
            )

        # Construction du panneau
        self._details_panel.content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(incident.reference_code, size=18, weight=ft.FontWeight.BOLD, color=UiComponents.PRIMARY),
                        ft.Container(
                            content=ft.Text(incident.statut.upper(), size=11, color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                            bgcolor=UiComponents.SECONDARY
                            if incident.statut == "ferme"
                            else (UiComponents.ACCENT if incident.statut == "en_cours" else ft.Colors.RED_700),
                            padding=ft.Padding(left=8, top=4, right=8, bottom=4),
                            border_radius=12,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Divider(height=1),
                ft.Text(f"Date : {incident.date_occurrence} à {incident.heure_occurrence}", size=14),
                ft.Text(f"Lieu : {incident.lieu}", size=14),
                ft.Text(f"Type : {incident.type_incident}", size=14),
                ft.Text(
                    f"Gravité : {incident.gravite}",
                    size=14,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.RED if incident.gravite in ("elevee", "critique") else ft.Colors.BLACK,
                ),
                ft.Text(f"Équipement : {incident.nom_equipement or '-'}", size=14),
                ft.Text("Description :", size=14, weight=ft.FontWeight.BOLD),
                ft.Text(incident.description, size=13, italic=True, color=ft.Colors.GREY_800),
                ft.Divider(height=1),
                # Section Victimes
                ft.Row(
                    [
                        ft.Text("Victimes", size=16, weight=ft.FontWeight.BOLD, color=UiComponents.PRIMARY),
                    ]
                ),
                ft.Column(victimes_controls, spacing=6),
                ft.Row(
                    [
                        self._victime_nom,
                        self._victime_prenom,
                        ft.IconButton(
                            icon=ft.Icons.ADD_CIRCLE,
                            icon_color=UiComponents.PRIMARY,
                            tooltip="Ajouter la victime",
                            on_click=self._add_victime,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    spacing=4,
                ),
                ft.Divider(height=1),
                # Section Pièces Jointes
                ft.Row(
                    [
                        ft.Text("Pièces jointes", size=16, weight=ft.FontWeight.BOLD, color=UiComponents.PRIMARY),
                        ft.IconButton(
                            icon=ft.Icons.UPLOAD_FILE,
                            icon_color=UiComponents.SECONDARY,
                            tooltip="Ajouter un fichier",
                            on_click=self._trigger_upload,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Column(pieces_controls, spacing=6),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _save_incident(self, _event) -> None:
        user = self._services.auth.current_user
        
        # Safely convert equipment value
        id_equip = None
        if self._equipements.value:
            try:
                id_equip = int(self._equipements.value)
            except (ValueError, TypeError):
                pass
        
        incident = IncidentDTO(
            id_incident=self._editing_id,
            reference_code=self._reference.value.strip(),
            date_occurrence=self._date.value.strip(),
            heure_occurrence=self._heure.value.strip(),
            type_incident=self._type.value.strip(),
            description=self._description.value.strip(),
            lieu=self._lieu.value.strip(),
            gravite=self._gravite.value or "moyenne",
            statut="ouvert",
            id_declarant=user.id_user if user else None,
            id_equip=id_equip,
        )
        success, message = self._services.incident.verify_and_declare(incident)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._cancel_button.visible = False
            self._reference.value = self._services.incident.next_reference()
            self._description.value = ""
            self._lieu.value = ""
            self._type.value = ""
            self._date.value = ""
            self._heure.value = ""
            self._refresh_table()
            self._refresh_details_panel()
        self._page.update()

    def _cancel_edit(self, _event) -> None:
        self._editing_id = None
        self._cancel_button.visible = False
        self._reference.value = self._services.incident.next_reference()
        self._description.value = ""
        self._lieu.value = ""
        self._type.value = ""
        self._date.value = ""
        self._heure.value = ""
        self._page.update()

    def _show_date_picker(self, _event) -> None:
        self._date_picker.open = True
        self._page.update()

    def _on_date_selected(self, e) -> None:
        self._date.value = e.control.value.strftime("%Y-%m-%d")
        self._page.update()

    def _show_time_picker(self, _event) -> None:
        self._time_picker.open = True
        self._page.update()

    def _on_time_selected(self, e) -> None:
        self._heure.value = e.control.value.strftime("%H:%M:%S")
        self._page.update()

    def _edit_incident(self, incident_id: int) -> None:
        incidents = self._services.incident.retrieve_all()
        incident = next((i for i in incidents if i.id_incident == incident_id), None)
        if not incident:
            UiComponents.snack(self._page, "Incident introuvable.", False)
            return
        self._editing_id = incident.id_incident
        self._reference.value = incident.reference_code
        self._date.value = incident.date_occurrence
        self._heure.value = incident.heure_occurrence
        self._type.value = incident.type_incident
        self._description.value = incident.description
        self._lieu.value = incident.lieu
        self._gravite.value = incident.gravite
        if incident.id_equip:
            self._equipements.value = str(incident.id_equip)
        self._cancel_button.visible = True
        self._page.update()

    def _delete_incident(self, incident_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.incident.remove(incident_id)
            if success:
                UiComponents.snack(self._page, "Incident supprimé.", True)
                if self._selected_incident_id == incident_id:
                    self._selected_incident_id = None
                self._refresh_table()
                self._refresh_details_panel()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cet incident ?", _do_delete)

    def _add_victime(self, _event) -> None:
        if self._selected_incident_id is None:
            UiComponents.snack(self._page, "Aucun incident disponible.", False)
            return
        nom = self._victime_nom.value.strip()
        prenom = self._victime_prenom.value.strip()
        if not nom:
            UiComponents.snack(self._page, "Le nom de la victime est requis.", False)
            return
        victime = VictimeDTO(
            id_victime=None,
            nom=nom,
            prenom=prenom,
            role="employe",
            contact="",
            id_incident=self._selected_incident_id,
        )
        success, message = self._services.incident.add_victime(victime)
        UiComponents.snack(self._page, message, success)
        if success:
            self._victime_nom.value = ""
            self._victime_prenom.value = ""
            self._refresh_details_panel()
        self._page.update()


class ActionModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._description = UiComponents.text_field("Description", multiline=True)
        self._echeance = UiComponents.text_field("Échéance (AAAA-MM-JJ)")
        self._commentaire = UiComponents.text_field("Commentaire clôture")
        self._incidents = UiComponents.dropdown("Incident", [])
        self._risques = UiComponents.dropdown("Risque (optionnel)", [])
        self._responsables = UiComponents.dropdown("Responsable", [])
        self._statut = UiComponents.dropdown("Statut", ["planifie", "en_cours", "termine"], "planifie")
        self._selected_action_id: int | None = None
        self._editing_id: int | None = None
        self._cancel_button = ft.TextButton("Annuler", on_click=self._cancel_edit, visible=False)
        self._date_picker = ft.DatePicker(on_change=self._on_date_selected)
        self._date_btn = ft.Container(
            content=ft.Icon(ft.Icons.CALENDAR_MONTH),
            tooltip="Choisir une date",
            on_click=self._show_date_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )

    def build(self) -> ft.Control:
        self._refresh_dropdowns()
        self._refresh_table()
        if self._date_picker not in self._page.overlay:
            self._page.overlay.append(self._date_picker)

        form_panel = ft.Column(
            [
                ft.Text("Détails de l'action corrective", size=16, weight=ft.FontWeight.BOLD),
                self._description,
                ft.Row([self._echeance, self._date_btn], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Row([self._incidents, self._risques, self._responsables], spacing=8),
                self._statut,
                self._commentaire,
                ft.Row(
                    [
                        UiComponents.primary_button("Créer l'action", self._create_action),
                        UiComponents.primary_button("Mettre à jour le statut", self._update_status),
                        UiComponents.primary_button("Clôturer", self._close_action),
                        self._cancel_button,
                    ],
                    spacing=8,
                    wrap=True,
                ),
            ],
            spacing=12,
        )

        list_panel = self._table_container

        tabs = ft.Tabs(
            length=2,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=[ft.Tab(label="Formulaire"), ft.Tab(label="Liste")]),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(content=form_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                            ft.Container(content=list_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                        ],
                    ),
                ],
            ),
        )

        return ft.Column(
            [
                UiComponents.section_title("Actions correctives"),
                tabs,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_dropdowns(self) -> None:
        incidents = self._services.incident.retrieve_all()
        risques = self._services.risque.retrieve_all()
        users = self._services.auth.list_users()
        self._incidents.options = [
            ft.dropdown.Option(key=str(item.id_incident), text=item.reference_code) for item in incidents
        ]
        self._risques.options = [ft.dropdown.Option(key="", text="—")] + [
            ft.dropdown.Option(key=str(item.id_risque), text=item.titre) for item in risques
        ]
        self._responsables.options = [
            ft.dropdown.Option(key=str(item.id_user), text=item.username) for item in users
        ]
        if incidents:
            self._incidents.value = str(incidents[0].id_incident)
        if users:
            self._responsables.value = str(users[0].id_user)

    def _refresh_table(self) -> None:
        actions = self._services.action.retrieve_all()
        
        def make_on_select(act_id: int):
            return lambda e: self._on_action_selected(act_id)
        
        rows = []
        for item in actions:
            row = ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(item.id_action))),
                    ft.DataCell(ft.Text(item.reference_incident or "-")),
                    ft.DataCell(ft.Text(item.titre_risque or "-")),
                    ft.DataCell(ft.Text(item.statut)),
                    ft.DataCell(ft.Text(item.date_echeance)),
                    ft.DataCell(ft.Text(item.nom_responsable)),
                    ft.DataCell(ft.Row([
                        ft.IconButton(
                            icon=ft.Icons.EDIT,
                            icon_size=18,
                            icon_color=ft.Colors.BLUE,
                            tooltip="Modifier",
                            on_click=lambda e, i=item.id_action: self._edit_action(i),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE,
                            icon_size=18,
                            icon_color=ft.Colors.RED,
                            tooltip="Supprimer",
                            on_click=lambda e, i=item.id_action: self._delete_action(i),
                        ),
                    ], spacing=4)),
                ],
                selected=(self._selected_action_id == item.id_action),
                on_select_change=make_on_select(item.id_action),
            )
            rows.append(row)
        
        table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Incident", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Risque", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Statut", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Échéance", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Responsable", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Actions", weight=ft.FontWeight.BOLD)),
            ],
            rows=rows,
            border=ft.Border.all(width=1, color=ft.Colors.GREY_300),
            border_radius=8,
            show_checkbox_column=False,
        )
        self._table_container.controls = [ft.Container(content=table, bgcolor=ft.Colors.WHITE, padding=8, border_radius=8)]
        if actions:
            self._selected_action_id = actions[0].id_action
    
    def _on_action_selected(self, action_id: int) -> None:
        self._selected_action_id = action_id
        self._refresh_table()
        self._page.update()

    def _get_selected_action(self) -> ActionCorrectiveDTO | None:
        actions = self._services.action.retrieve_all()
        for action in actions:
            if action.id_action == self._selected_action_id:
                return action
        return actions[0] if actions else None

    def _create_action(self, _event) -> None:
        # Safely convert dropdown values
        id_incident = None
        if self._incidents.value:
            try:
                id_incident = int(self._incidents.value)
            except (ValueError, TypeError):
                pass
        
        id_risque = None
        if self._risques.value:
            try:
                id_risque = int(self._risques.value)
            except (ValueError, TypeError):
                pass
        
        responsable_id = None
        if self._responsables.value:
            try:
                responsable_id = int(self._responsables.value)
            except (ValueError, TypeError):
                pass
        
        action = ActionCorrectiveDTO(
            id_action=self._editing_id,
            id_incident=id_incident,
            id_risque=id_risque,
            description=self._description.value.strip(),
            responsable_id=responsable_id,
            date_creation="",
            date_echeance=self._echeance.value.strip(),
            statut="planifie",
            commentaire_cloture="",
        )
        success, message = self._services.action.verify_and_create(action)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._cancel_button.visible = False
            self._description.value = ""
            self._echeance.value = ""
            self._commentaire.value = ""
            self._refresh_table()
        self._page.update()

    def _cancel_edit(self, _event) -> None:
        self._editing_id = None
        self._cancel_button.visible = False
        self._description.value = ""
        self._echeance.value = ""
        self._commentaire.value = ""
        self._page.update()

    def _edit_action(self, action_id: int) -> None:
        actions = self._services.action.retrieve_all()
        action = next((a for a in actions if a.id_action == action_id), None)
        if not action:
            UiComponents.snack(self._page, "Action introuvable.", False)
            return
        self._editing_id = action.id_action
        self._description.value = action.description
        self._echeance.value = action.date_echeance
        if action.id_incident:
            self._incidents.value = str(action.id_incident)
        if action.id_risque:
            self._risques.value = str(action.id_risque)
        if action.responsable_id:
            self._responsables.value = str(action.responsable_id)
        self._statut.value = action.statut
        self._cancel_button.visible = True
        self._page.update()

    def _show_date_picker(self, _event) -> None:
        self._date_picker.open = True
        self._page.update()

    def _on_date_selected(self, e) -> None:
        self._echeance.value = e.control.value.strftime("%Y-%m-%d")
        self._page.update()

    def _delete_action(self, action_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.action.remove(action_id)
            if success:
                UiComponents.snack(self._page, "Action supprimée.", True)
                if self._selected_action_id == action_id:
                    self._selected_action_id = None
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cette action corrective ?", _do_delete)

    def _update_status(self, _event) -> None:
        action = self._get_selected_action()
        if action is None:
            UiComponents.snack(self._page, "Aucune action disponible.", False)
            return
        success, message = self._services.action.update_status(action, self._statut.value or "planifie")
        UiComponents.snack(self._page, message, success)
        self._refresh_table()
        self._page.update()

    def _close_action(self, _event) -> None:
        action = self._get_selected_action()
        if action is None:
            UiComponents.snack(self._page, "Aucune action disponible.", False)
            return
        success, message = self._services.action.close_action(action, self._commentaire.value.strip())
        UiComponents.snack(self._page, message, success)
        self._refresh_table()
        self._page.update()


class RisqueModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._categorie = UiComponents.text_field("Catégorie")
        self._titre = UiComponents.text_field("Titre")
        self._description = UiComponents.text_field("Description", multiline=True)
        self._probabilite = UiComponents.dropdown("Probabilité", ["faible", "moyenne", "elevee"], "moyenne")
        self._gravite = UiComponents.dropdown("Gravité", ["faible", "moyenne", "elevee"], "moyenne")
        self._date = UiComponents.text_field("Date détection (AAAA-MM-JJ)")
        self._date_picker = ft.DatePicker(on_change=self._on_date_selected)
        self._date_btn = ft.Container(
            content=ft.Icon(ft.Icons.CALENDAR_MONTH),
            tooltip="Choisir une date",
            on_click=self._show_date_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )
        self._editing_id: int | None = None
        self._cancel_button = ft.TextButton("Annuler", on_click=self._cancel_edit, visible=False)

    def build(self) -> ft.Control:
        self._refresh_table()
        if self._date_picker not in self._page.overlay:
            self._page.overlay.append(self._date_picker)

        form_panel = ft.Column(
            [
                ft.Text("Détails du risque", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([self._categorie, self._titre], spacing=8),
                self._description,
                ft.Row([self._probabilite, self._gravite, self._date, self._date_btn], spacing=8),
                ft.Row(
                    [
                        UiComponents.primary_button("Enregistrer le risque", self._save),
                        self._cancel_button,
                    ],
                    spacing=8,
                ),
            ],
            spacing=12,
        )

        list_panel = self._table_container

        tabs = ft.Tabs(
            length=2,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=[ft.Tab(label="Formulaire"), ft.Tab(label="Liste")]),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(content=form_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                            ft.Container(content=list_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                        ],
                    ),
                ],
            ),
        )

        return ft.Column(
            [
                UiComponents.section_title("Risques"),
                tabs,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_table(self) -> None:
        risques = self._services.risque.retrieve_all()
        rows = [
            [item.titre, item.categorie, item.probabilite, item.gravite, str(item.niveau_risque), item.date_detection]
            for item in risques
        ]
        row_ids = [item.id_risque for item in risques]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Titre", "Catégorie", "Prob.", "Grav.", "Niveau", "Date"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_risque,
                on_delete=self._delete_risque,
            )
        ]

    def _save(self, _event) -> None:
        user = self._services.auth.current_user
        risque = RisqueDTO(
            id_risque=self._editing_id,
            categorie=self._categorie.value.strip(),
            titre=self._titre.value.strip(),
            description=self._description.value.strip(),
            probabilite=self._probabilite.value or "moyenne",
            gravite=self._gravite.value or "moyenne",
            niveau_risque=0,
            detecte_par=user.id_user if user else None,
            date_detection=self._date.value.strip(),
        )
        success, message = self._services.risque.verify_and_save(risque)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._cancel_button.visible = False
            self._categorie.value = ""
            self._titre.value = ""
            self._description.value = ""
            self._date.value = ""
            self._refresh_table()
        self._page.update()

    def _cancel_edit(self, _event) -> None:
        self._editing_id = None
        self._cancel_button.visible = False
        self._categorie.value = ""
        self._titre.value = ""
        self._description.value = ""
        self._date.value = ""
        self._page.update()

    def _show_date_picker(self, _event) -> None:
        self._date_picker.open = True
        self._page.update()

    def _on_date_selected(self, e) -> None:
        self._date.value = e.control.value.strftime("%Y-%m-%d")
        self._page.update()

    def _edit_risque(self, risque_id: int) -> None:
        risques = self._services.risque.retrieve_all()
        risque = next((r for r in risques if r.id_risque == risque_id), None)
        if not risque:
            UiComponents.snack(self._page, "Risque introuvable.", False)
            return
        self._editing_id = risque.id_risque
        self._categorie.value = risque.categorie
        self._titre.value = risque.titre
        self._description.value = risque.description
        self._probabilite.value = risque.probabilite
        self._gravite.value = risque.gravite
        self._date.value = risque.date_detection
        self._cancel_button.visible = True
        self._page.update()

    def _delete_risque(self, risque_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.risque.remove(risque_id)
            if success:
                UiComponents.snack(self._page, "Risque supprimé.", True)
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer ce risque ?", _do_delete)


class InspectionModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._date = UiComponents.text_field("Date inspection")
        self._date_picker = ft.DatePicker(on_change=self._on_date_selected)
        self._date_btn = ft.Container(
            content=ft.Icon(ft.Icons.CALENDAR_MONTH),
            tooltip="Choisir une date",
            on_click=self._show_date_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )
        self._resultat = UiComponents.dropdown("Résultat", ["conforme", "non_conforme", "a_verifier"], "a_verifier")
        self._rapport = UiComponents.text_field("Rapport", multiline=True)
        self._sites = UiComponents.dropdown("Site", [])
        self._inspecteurs = UiComponents.dropdown("Inspecteur", [])
        self._inspections = UiComponents.dropdown("Inspection", [])
        self._risques = UiComponents.dropdown("Risque à lier", [])
        self._link_result = UiComponents.text_field("Résultat contrôle risque")
        self._editing_id: int | None = None
        self._cancel_button = ft.TextButton("Annuler", on_click=self._cancel_edit, visible=False)

    def build(self) -> ft.Control:
        self._refresh_dropdowns()
        self._refresh_table()
        if self._date_picker not in self._page.overlay:
            self._page.overlay.append(self._date_picker)

        form_panel = ft.Column(
            [
                ft.Text("Détails de l'inspection", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([self._date, self._date_btn, self._sites, self._inspecteurs], spacing=8),
                ft.Row([self._resultat, self._rapport], spacing=8),
                ft.Row(
                    [
                        UiComponents.primary_button("Enregistrer l'inspection", self._save),
                        self._cancel_button,
                    ],
                    spacing=8,
                ),
                ft.Divider(height=1),
                ft.Text("Lier un risque à une inspection", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([self._inspections, self._risques, self._link_result], spacing=8),
                UiComponents.primary_button("Lier le risque", self._link_risque),
            ],
            spacing=12,
        )

        list_panel = self._table_container

        tabs = ft.Tabs(
            length=2,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=[ft.Tab(label="Formulaire"), ft.Tab(label="Liste")]),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(content=form_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                            ft.Container(content=list_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                        ],
                    ),
                ],
            ),
        )

        return ft.Column(
            [
                UiComponents.section_title("Inspections"),
                tabs,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_dropdowns(self) -> None:
        sites = self._services.site.retrieve_all()
        users = self._services.auth.list_users()
        risques = self._services.risque.retrieve_all()
        inspections = self._services.inspection.retrieve_all()
        self._sites.options = [ft.dropdown.Option(key=str(s.id_site), text=s.nom) for s in sites]
        self._inspecteurs.options = [ft.dropdown.Option(key=str(u.id_user), text=u.username) for u in users]
        self._risques.options = [ft.dropdown.Option(key=str(r.id_risque), text=r.titre) for r in risques]
        self._inspections.options = [
            ft.dropdown.Option(key=str(i.id_inspection), text=f"Inspection #{i.id_inspection}") for i in inspections
        ]
        if sites:
            self._sites.value = str(sites[0].id_site)
        if users:
            self._inspecteurs.value = str(users[0].id_user)

    def _refresh_table(self) -> None:
        inspections = self._services.inspection.retrieve_all()
        rows = [
            [str(i.id_inspection), i.date_inspection, i.nom_site, i.resultat, i.nom_inspecteur]
            for i in inspections
        ]
        row_ids = [i.id_inspection for i in inspections]
        self._table_container.controls = [
            UiComponents.data_table(
                ["ID", "Date", "Site", "Résultat", "Inspecteur"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_inspection,
                on_delete=self._delete_inspection,
            )
        ]
        if inspections:
            self._inspections.value = str(inspections[-1].id_inspection)

    def _save(self, _event) -> None:
        # Safely convert dropdown values
        id_inspecteur = None
        if self._inspecteurs.value:
            try:
                id_inspecteur = int(self._inspecteurs.value)
            except (ValueError, TypeError):
                pass
        
        id_site = None
        if self._sites.value:
            try:
                id_site = int(self._sites.value)
            except (ValueError, TypeError):
                pass
        
        inspection = InspectionDTO(
            id_inspection=self._editing_id,
            date_inspection=self._date.value.strip(),
            id_inspecteur=id_inspecteur,
            id_site=id_site,
            resultat=self._resultat.value or "a_verifier",
            rapport=self._rapport.value.strip(),
        )
        success, message = self._services.inspection.verify_and_save(inspection)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._cancel_button.visible = False
            self._date.value = ""
            self._rapport.value = ""
            self._refresh_dropdowns()
            self._refresh_table()
        self._page.update()

    def _cancel_edit(self, _event) -> None:
        self._editing_id = None
        self._cancel_button.visible = False
        self._date.value = ""
        self._rapport.value = ""
        self._page.update()

    def _show_date_picker(self, _event) -> None:
        self._date_picker.open = True
        self._page.update()

    def _on_date_selected(self, e) -> None:
        self._date.value = e.control.value.strftime("%Y-%m-%d")
        self._page.update()

    def _edit_inspection(self, inspection_id: int) -> None:
        inspections = self._services.inspection.retrieve_all()
        inspection = next((i for i in inspections if i.id_inspection == inspection_id), None)
        if not inspection:
            UiComponents.snack(self._page, "Inspection introuvable.", False)
            return
        self._editing_id = inspection.id_inspection
        self._date.value = inspection.date_inspection
        self._resultat.value = inspection.resultat
        self._rapport.value = inspection.rapport
        if inspection.id_site:
            self._sites.value = str(inspection.id_site)
        if inspection.id_inspecteur:
            self._inspecteurs.value = str(inspection.id_inspecteur)
        self._cancel_button.visible = True
        self._page.update()

    def _delete_inspection(self, inspection_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.inspection.remove(inspection_id)
            if success:
                UiComponents.snack(self._page, "Inspection supprimée.", True)
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cette inspection ?", _do_delete)

    def _link_risque(self, _event) -> None:
        if not self._inspections.value or not self._risques.value:
            UiComponents.snack(self._page, "Inspection et risque requis.", False)
            return
        
        # Safely convert dropdown values
        try:
            id_inspection = int(self._inspections.value)
            id_risque = int(self._risques.value)
        except (ValueError, TypeError):
            UiComponents.snack(self._page, "Sélection invalide.", False)
            return
        
        link = InspectionRisqueDTO(
            id_inspection=id_inspection,
            id_risque=id_risque,
            resultat=self._link_result.value.strip(),
        )
        success, message = self._services.inspection.link_risque(link)
        UiComponents.snack(self._page, message, success)
        self._page.update()


class EmployeModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._nom = UiComponents.text_field("Nom")
        self._prenom = UiComponents.text_field("Prénom")
        self._email = UiComponents.text_field("Email")
        self._telephone = UiComponents.text_field("Téléphone")
        self._fonction = UiComponents.text_field("Fonction")
        self._departement = UiComponents.text_field("Département")
        self._sexe = UiComponents.dropdown("Sexe", ["M", "F"], "M")
        self._age = UiComponents.text_field("Âge", "30")
        self._editing_id: int | None = None

    def build(self) -> ft.Control:
        self._refresh_table()
        return ft.Column(
            [
                UiComponents.section_title("Employés"),
                ft.Row([self._nom, self._prenom, self._email, self._telephone]),
                ft.Row([self._fonction, self._departement, self._sexe, self._age]),
                UiComponents.primary_button("Enregistrer employé", self._save),
                self._table_container,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_table(self) -> None:
        employes = self._services.employe.retrieve_all()
        rows = [[e.nom, e.prenom, e.fonction, e.departement, e.email] for e in employes]
        row_ids = [e.id_employe for e in employes]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Nom", "Prénom", "Fonction", "Département", "Email"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_employe,
                on_delete=self._delete_employe,
            )
        ]

    def _save(self, _event) -> None:
        # Safely convert age
        try:
            age = int(self._age.value or "0")
        except (ValueError, TypeError):
            age = 0
        
        employe = EmployeDTO(
            id_employe=self._editing_id,
            nom=self._nom.value.strip(),
            prenom=self._prenom.value.strip(),
            email=self._email.value.strip(),
            telephone=self._telephone.value.strip(),
            fonction=self._fonction.value.strip(),
            departement=self._departement.value.strip(),
            sexe=self._sexe.value or "M",
            age=age,
        )
        success, message = self._services.employe.verify_and_save(employe)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._refresh_table()
        self._page.update()

    def _edit_employe(self, employe_id: int) -> None:
        employes = self._services.employe.retrieve_all()
        employe = next((e for e in employes if e.id_employe == employe_id), None)
        if not employe:
            UiComponents.snack(self._page, "Employé introuvable.", False)
            return
        self._editing_id = employe.id_employe
        self._nom.value = employe.nom
        self._prenom.value = employe.prenom
        self._email.value = employe.email
        self._telephone.value = employe.telephone
        self._fonction.value = employe.fonction
        self._departement.value = employe.departement
        self._sexe.value = employe.sexe
        self._age.value = str(employe.age)
        self._page.update()

    def _delete_employe(self, employe_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.employe.remove(employe_id)
            if success:
                UiComponents.snack(self._page, "Employé supprimé.", True)
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cet employé ?", _do_delete)


class SiteModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._nom = UiComponents.text_field("Nom")
        self._adresse = UiComponents.text_field("Adresse")
        self._ville = UiComponents.text_field("Ville")
        self._pays = UiComponents.text_field("Pays")
        self._editing_id: int | None = None

    def build(self) -> ft.Control:
        self._refresh_table()
        return ft.Column(
            [
                UiComponents.section_title("Sites"),
                ft.Row([self._nom, self._adresse, self._ville, self._pays]),
                UiComponents.primary_button("Enregistrer site", self._save),
                self._table_container,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_table(self) -> None:
        sites = self._services.site.retrieve_all()
        rows = [[s.nom, s.ville, s.pays, s.adresse] for s in sites]
        row_ids = [s.id_site for s in sites]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Nom", "Ville", "Pays", "Adresse"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_site,
                on_delete=self._delete_site,
            )
        ]

    def _save(self, _event) -> None:
        site = SiteDTO(
            id_site=self._editing_id,
            nom=self._nom.value.strip(),
            adresse=self._adresse.value.strip(),
            ville=self._ville.value.strip(),
            pays=self._pays.value.strip(),
        )
        success, message = self._services.site.verify_and_save(site)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._refresh_table()
        self._page.update()

    def _edit_site(self, site_id: int) -> None:
        sites = self._services.site.retrieve_all()
        site = next((s for s in sites if s.id_site == site_id), None)
        if not site:
            UiComponents.snack(self._page, "Site introuvable.", False)
            return
        self._editing_id = site.id_site
        self._nom.value = site.nom
        self._adresse.value = site.adresse
        self._ville.value = site.ville
        self._pays.value = site.pays
        self._page.update()

    def _delete_site(self, site_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.site.remove(site_id)
            if success:
                UiComponents.snack(self._page, "Site supprimé.", True)
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer ce site ?", _do_delete)


class EquipementModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._nom = UiComponents.text_field("Nom")
        self._type = UiComponents.text_field("Type")
        self._localisation = UiComponents.text_field("Localisation")
        self._sites = UiComponents.dropdown("Site", [])
        self._editing_id: int | None = None

    def build(self) -> ft.Control:
        sites = self._services.site.retrieve_all()
        self._sites.options = [ft.dropdown.Option(key=str(s.id_site), text=s.nom) for s in sites]
        if sites:
            self._sites.value = str(sites[0].id_site)
        self._refresh_table()
        return ft.Column(
            [
                UiComponents.section_title("Équipements"),
                ft.Row([self._nom, self._type, self._localisation, self._sites]),
                UiComponents.primary_button("Enregistrer équipement", self._save),
                self._table_container,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_table(self) -> None:
        equipements = self._services.equipement.retrieve_all()
        rows = [[e.nom, e.type_equip, e.localisation, e.nom_site] for e in equipements]
        row_ids = [e.id_equip for e in equipements]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Nom", "Type", "Localisation", "Site"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_equipement,
                on_delete=self._delete_equipement,
            )
        ]

    def _save(self, _event) -> None:
        # Safely convert dropdown value
        id_site = None
        if self._sites.value:
            try:
                id_site = int(self._sites.value)
            except (ValueError, TypeError):
                pass
        
        equipement = EquipementDTO(
            id_equip=self._editing_id,
            nom=self._nom.value.strip(),
            type_equip=self._type.value.strip(),
            localisation=self._localisation.value.strip(),
            id_site=id_site,
        )
        success, message = self._services.equipement.verify_and_save(equipement)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._refresh_table()
        self._page.update()

    def _edit_equipement(self, equipement_id: int) -> None:
        equipements = self._services.equipement.retrieve_all()
        equipement = next((e for e in equipements if e.id_equip == equipement_id), None)
        if not equipement:
            UiComponents.snack(self._page, "Équipement introuvable.", False)
            return
        self._editing_id = equipement.id_equip
        self._nom.value = equipement.nom
        self._type.value = equipement.type_equip
        self._localisation.value = equipement.localisation
        if equipement.id_site:
            self._sites.value = str(equipement.id_site)
        self._page.update()

    def _delete_equipement(self, equipement_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.equipement.remove(equipement_id)
            if success:
                UiComponents.snack(self._page, "Équipement supprimé.", True)
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cet équipement ?", _do_delete)


class MaintenanceModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._date = UiComponents.text_field("Date")
        self._date_picker = ft.DatePicker(on_change=self._on_date_selected)
        self._date_btn = ft.Container(
            content=ft.Icon(ft.Icons.CALENDAR_MONTH),
            tooltip="Choisir une date",
            on_click=self._show_date_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )
        self._type = UiComponents.text_field("Type maintenance")
        self._notes = UiComponents.text_field("Notes", multiline=True)
        self._equipements = UiComponents.dropdown("Équipement", [])
        self._techniciens = UiComponents.dropdown("Technicien", [])
        self._editing_id: int | None = None
        self._cancel_button = ft.TextButton("Annuler", on_click=self._cancel_edit, visible=False)

    def build(self) -> ft.Control:
        equipements = self._services.equipement.retrieve_all()
        employes = self._services.employe.retrieve_all()
        self._equipements.options = [
            ft.dropdown.Option(key=str(e.id_equip), text=e.nom) for e in equipements
        ]
        self._techniciens.options = [
            ft.dropdown.Option(key=str(e.id_employe), text=f"{e.nom} {e.prenom}") for e in employes
        ]
        if equipements:
            self._equipements.value = str(equipements[0].id_equip)
        if employes:
            self._techniciens.value = str(employes[0].id_employe)
        self._refresh_table()
        if self._date_picker not in self._page.overlay:
            self._page.overlay.append(self._date_picker)

        form_panel = ft.Column(
            [
                ft.Text("Détails de la maintenance", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([self._date, self._date_btn, self._type, self._equipements], spacing=8),
                self._techniciens,
                self._notes,
                ft.Row(
                    [
                        UiComponents.primary_button("Enregistrer la maintenance", self._save),
                        self._cancel_button,
                    ],
                    spacing=8,
                ),
            ],
            spacing=12,
        )

        list_panel = self._table_container

        tabs = ft.Tabs(
            length=2,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=[ft.Tab(label="Formulaire"), ft.Tab(label="Liste")]),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(content=form_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                            ft.Container(content=list_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                        ],
                    ),
                ],
            ),
        )

        return ft.Column(
            [
                UiComponents.section_title("Maintenances"),
                tabs,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_table(self) -> None:
        maintenances = self._services.maintenance.retrieve_all()
        rows = [
            [m.date_maintenance, m.type_maintenance, m.nom_equipement, m.nom_technicien]
            for m in maintenances
        ]
        row_ids = [m.id_maintenance for m in maintenances]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Date", "Type", "Équipement", "Technicien"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_maintenance,
                on_delete=self._delete_maintenance,
            )
        ]

    def _save(self, _event) -> None:
        # Safely convert dropdown values
        id_equip = None
        if self._equipements.value:
            try:
                id_equip = int(self._equipements.value)
            except (ValueError, TypeError):
                pass
        
        technicien_id = None
        if self._techniciens.value:
            try:
                technicien_id = int(self._techniciens.value)
            except (ValueError, TypeError):
                pass
        
        maintenance = MaintenanceDTO(
            id_maintenance=self._editing_id,
            id_equip=id_equip,
            date_maintenance=self._date.value.strip(),
            type_maintenance=self._type.value.strip(),
            technicien_id=technicien_id,
            notes=self._notes.value.strip(),
        )
        success, message = self._services.maintenance.verify_and_save(maintenance)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._cancel_button.visible = False
            self._date.value = ""
            self._type.value = ""
            self._notes.value = ""
            self._refresh_table()
        self._page.update()

    def _cancel_edit(self, _event) -> None:
        self._editing_id = None
        self._cancel_button.visible = False
        self._date.value = ""
        self._type.value = ""
        self._notes.value = ""
        self._page.update()

    def _show_date_picker(self, _event) -> None:
        self._date_picker.open = True
        self._page.update()

    def _on_date_selected(self, e) -> None:
        self._date.value = e.control.value.strftime("%Y-%m-%d")
        self._page.update()

    def _edit_maintenance(self, maintenance_id: int) -> None:
        maintenances = self._services.maintenance.retrieve_all()
        maintenance = next((m for m in maintenances if m.id_maintenance == maintenance_id), None)
        if not maintenance:
            UiComponents.snack(self._page, "Maintenance introuvable.", False)
            return
        self._editing_id = maintenance.id_maintenance
        self._date.value = maintenance.date_maintenance
        self._type.value = maintenance.type_maintenance
        self._notes.value = maintenance.notes
        if maintenance.id_equip:
            self._equipements.value = str(maintenance.id_equip)
        if maintenance.technicien_id:
            self._techniciens.value = str(maintenance.technicien_id)
        self._cancel_button.visible = True
        self._page.update()

    def _delete_maintenance(self, maintenance_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.maintenance.remove(maintenance_id)
            if success:
                UiComponents.snack(self._page, "Maintenance supprimée.", True)
                self._refresh_table()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cette maintenance ?", _do_delete)


class FormationModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._inscription_container = ft.Column(scroll=ft.ScrollMode.AUTO)
        self._theme = UiComponents.text_field("Thème")
        self._date = UiComponents.text_field("Date")
        self._date_picker = ft.DatePicker(on_change=self._on_date_selected)
        self._date_btn = ft.Container(
            content=ft.Icon(ft.Icons.CALENDAR_MONTH),
            tooltip="Choisir une date",
            on_click=self._show_date_picker,
            width=40,
            height=40,
            border_radius=8,
            ink=True,
            padding=8,
        )
        self._formateur = UiComponents.text_field("Formateur")
        self._duree = UiComponents.text_field("Durée (jours)", "1")
        self._validite = UiComponents.text_field("Validité (mois)", "12")
        self._employes = UiComponents.dropdown("Employé", [])
        self._formations = UiComponents.dropdown("Formation", [])
        self._statut = UiComponents.text_field("Statut inscription", "inscrit")
        self._editing_id: int | None = None
        self._cancel_button = ft.TextButton("Annuler", on_click=self._cancel_edit, visible=False)

    def build(self) -> ft.Control:
        employes = self._services.employe.retrieve_all()
        formations = self._services.formation.retrieve_all()
        self._employes.options = [
            ft.dropdown.Option(key=str(e.id_employe), text=f"{e.nom} {e.prenom}") for e in employes
        ]
        self._formations.options = [
            ft.dropdown.Option(key=str(f.id_formation), text=f.theme) for f in formations
        ]
        if employes:
            self._employes.value = str(employes[0].id_employe)
        if formations:
            self._formations.value = str(formations[0].id_formation)
        if self._date_picker not in self._page.overlay:
            self._page.overlay.append(self._date_picker)
        self._refresh_tables()

        form_panel = ft.Column(
            [
                ft.Text("Détails de la formation", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([self._theme, self._date, self._date_btn, self._formateur], spacing=8),
                ft.Row([self._duree, self._validite], spacing=8),
                ft.Row(
                    [
                        UiComponents.primary_button("Enregistrer la formation", self._save_formation),
                        self._cancel_button,
                    ],
                    spacing=8,
                ),
                ft.Divider(height=1),
                ft.Text("Inscrire un employé", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([self._employes, self._formations, self._statut], spacing=8),
                UiComponents.primary_button("Inscrire", self._inscrire),
                ft.Divider(height=1),
                ft.Text("Inscriptions enregistrées", size=14, weight=ft.FontWeight.BOLD),
                self._inscription_container,
            ],
            spacing=12,
        )

        list_panel = self._table_container

        tabs = ft.Tabs(
            length=2,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(tabs=[ft.Tab(label="Formulaire"), ft.Tab(label="Liste")]),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(content=form_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                            ft.Container(content=list_panel, bgcolor=ft.Colors.WHITE, padding=12, expand=True),
                        ],
                    ),
                ],
            ),
        )

        return ft.Column(
            [
                UiComponents.section_title("Formations"),
                tabs,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_tables(self) -> None:
        formations = self._services.formation.retrieve_all()
        inscriptions = self._services.formation.list_inscriptions()
        formation_rows = [[f.theme, f.date_formation, f.formateur, str(f.duree_jours), str(f.validite_mois)] for f in formations]
        formation_ids = [f.id_formation for f in formations]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Thème", "Date", "Formateur", "Durée", "Validité"],
                formation_rows,
                row_ids=formation_ids,
                on_edit=self._edit_formation,
                on_delete=self._delete_formation,
            )
        ]
        self._inscription_container.controls = [
            UiComponents.data_table(
                ["Employé", "Formation", "Statut"],
                [[i.nom_employe, i.theme_formation, i.statut] for i in inscriptions],
            )
        ]

    def _save_formation(self, _event) -> None:
        # Safely convert numeric values
        try:
            duree_jours = int(self._duree.value or "1")
        except (ValueError, TypeError):
            duree_jours = 1
        
        try:
            validite_mois = int(self._validite.value or "12")
        except (ValueError, TypeError):
            validite_mois = 12
        
        formation = FormationDTO(
            id_formation=self._editing_id,
            theme=self._theme.value.strip(),
            date_formation=self._date.value.strip(),
            formateur=self._formateur.value.strip(),
            duree_jours=duree_jours,
            validite_mois=validite_mois,
        )
        success, message = self._services.formation.verify_and_save(formation)
        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._cancel_button.visible = False
            self._theme.value = ""
            self._date.value = ""
            self._formateur.value = ""
            self._refresh_tables()
        self._page.update()

    def _cancel_edit(self, _event) -> None:
        self._editing_id = None
        self._cancel_button.visible = False
        self._theme.value = ""
        self._date.value = ""
        self._formateur.value = ""
        self._page.update()

    def _show_date_picker(self, _event) -> None:
        self._date_picker.open = True
        self._page.update()

    def _on_date_selected(self, e) -> None:
        self._date.value = e.control.value.strftime("%Y-%m-%d")
        self._page.update()

    def _edit_formation(self, formation_id: int) -> None:
        formations = self._services.formation.retrieve_all()
        formation = next((f for f in formations if f.id_formation == formation_id), None)
        if not formation:
            UiComponents.snack(self._page, "Formation introuvable.", False)
            return
        self._editing_id = formation.id_formation
        self._theme.value = formation.theme
        self._date.value = formation.date_formation
        self._formateur.value = formation.formateur
        self._duree.value = str(formation.duree_jours)
        self._validite.value = str(formation.validite_mois)
        self._cancel_button.visible = True
        self._page.update()

    def _delete_formation(self, formation_id: int) -> None:
        def _do_delete() -> None:
            success = self._services.formation.remove(formation_id)
            if success:
                UiComponents.snack(self._page, "Formation supprimée.", True)
                self._refresh_tables()
            else:
                UiComponents.snack(self._page, "Erreur lors de la suppression.", False)
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cette formation ?", _do_delete)

    def _inscrire(self, _event) -> None:
        if not self._employes.value or not self._formations.value:
            UiComponents.snack(self._page, "Employé et formation requis.", False)
            return
        
        # Safely convert dropdown values
        try:
            id_employe = int(self._employes.value)
            id_formation = int(self._formations.value)
        except (ValueError, TypeError):
            UiComponents.snack(self._page, "Sélection invalide.", False)
            return
        
        inscription = EmployeFormationDTO(
            id_employe=id_employe,
            id_formation=id_formation,
            statut=self._statut.value.strip(),
        )
        success, message = self._services.formation.inscrire_employe(inscription)
        UiComponents.snack(self._page, message, success)
        if success:
            self._refresh_tables()
        self._page.update()


class UtilisateurModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        self._username = UiComponents.text_field("Nom d'utilisateur")
        self._password = UiComponents.text_field("Mot de passe", password=True)
        self._employes = UiComponents.dropdown("Employé lié", [])
        self._role = UiComponents.dropdown(
            "Rôle",
            ["operateur", "responsable_hse", "superviseur", "inspecteur", "auditeur", "admin"],
            "operateur",
        )
        self._editing_id: int | None = None

    def build(self) -> ft.Control:
        self._refresh_employes()
        self._refresh_table()
        return ft.Column(
            [
                UiComponents.section_title("Utilisateurs"),
                ft.Row([self._username, self._password]),
                ft.Row([self._employes, self._role]),
                UiComponents.primary_button("Enregistrer utilisateur", self._save),
                self._table_container,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
        )

    def _refresh_employes(self) -> None:
        employes = self._services.employe.retrieve_all()
        self._employes.options = [
            ft.dropdown.Option(key=str(e.id_employe), text=f"{e.prenom} {e.nom}") for e in employes
        ]

    def _refresh_table(self) -> None:
        users = self._services.auth.list_users()
        rows = [[u.username, f"{u.prenom_employe} {u.nom_employe}", u.role] for u in users]
        row_ids = [u.id_user for u in users]
        self._table_container.controls = [
            UiComponents.data_table(
                ["Username", "Employé", "Rôle"],
                rows,
                row_ids=row_ids,
                on_edit=self._edit_user,
                on_delete=self._delete_user,
            )
        ]

    def _save(self, _event) -> None:
        username = self._username.value.strip()
        password = self._password.value.strip()
        try:
            id_employe = int(self._employes.value) if self._employes.value else None
        except (ValueError, TypeError):
            id_employe = None
        role = self._role.value or "operateur"

        if self._editing_id:
            success, message = self._services.auth.update_user(
                self._editing_id,
                username=username or None,
                password=password or None,
                id_employe=id_employe,
                role=role,
            )
        else:
            if not password:
                UiComponents.snack(self._page, "Mot de passe requis pour un nouvel utilisateur.", False)
                self._page.update()
                return
            success, message = self._services.auth.create_user(username, password, id_employe or 0, role)

        UiComponents.snack(self._page, message, success)
        if success:
            self._editing_id = None
            self._username.value = ""
            self._password.value = ""
            self._refresh_table()
        self._page.update()

    def _edit_user(self, user_id: int) -> None:
        users = self._services.auth.list_users()
        user = next((u for u in users if u.id_user == user_id), None)
        if not user:
            UiComponents.snack(self._page, "Utilisateur introuvable.", False)
            return
        self._editing_id = user.id_user
        self._username.value = user.username
        self._password.value = ""
        self._employes.value = str(user.id_employe) if user.id_employe else None
        self._role.value = user.role
        self._page.update()

    def _delete_user(self, user_id: int) -> None:
        def _do_delete() -> None:
            success, message = self._services.auth.delete_user(user_id)
            UiComponents.snack(self._page, message, success)
            if success:
                self._refresh_table()
            self._page.update()
        UiComponents.confirm_dialog(self._page, "Confirmation", "Supprimer cet utilisateur ?", _do_delete)


class RapportModuleView:
    def __init__(self, page: ft.Page, services: ServiceContainer) -> None:
        self._page = page
        self._services = services
        self._report_text = ft.Text("", selectable=True)

    def build(self) -> ft.Control:
        summary = self._services.rapport.build_summary()
        self._report_text.value = (
            f"Incidents totaux : {summary.total_incidents}\n"
            f"Incidents ouverts : {summary.incidents_ouverts}\n"
            f"Incidents critiques : {summary.incidents_critiques}\n"
            f"Risques : {summary.total_risques}\n"
            f"Risques élevés : {summary.risques_eleves}\n"
            f"Actions en cours : {summary.actions_en_cours}\n"
            f"Actions terminées : {summary.actions_terminees}\n"
            f"Inspections non conformes : {summary.inspections_non_conformes}\n"
            f"Formations actives : {summary.formations_actives}"
        )
        return ft.Column(
            [
                UiComponents.section_title("Rapports HSE"),
                self._report_text,
                UiComponents.primary_button("Exporter rapport (.txt)", self._export),
            ],
            expand=True,
            spacing=12,
        )

    def _export(self, _event) -> None:
        success, message = self._services.rapport.export_report()
        UiComponents.snack(self._page, message, success)
        self._page.update()
