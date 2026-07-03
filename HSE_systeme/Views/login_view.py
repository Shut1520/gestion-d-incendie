from typing import Callable

import flet as ft

from Views.components import UiComponents
from Views.service_container import ServiceContainer


class LoginView:
    def __init__(
        self,
        page: ft.Page,
        services: ServiceContainer,
        on_success: Callable[[], None],
    ) -> None:
        self._page = page
        self._services = services
        self._on_success = on_success
        self._username = UiComponents.text_field("Nom d'utilisateur")
        self._password = UiComponents.text_field("Mot de passe", password=True)
        self._error = ft.Text("", color=ft.Colors.ERROR)

    def build(self) -> ft.Control:
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text("HSE Système", size=32, weight=ft.FontWeight.BOLD, color=UiComponents.PRIMARY),
                    ft.Text("Suivi des risques industriels et accidents de travail", color=ft.Colors.GREY_700),
                    self._username,
                    self._password,
                    self._error,
                    UiComponents.primary_button("Se connecter", self._handle_login),
                ],
                tight=True,
                spacing=16,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            width=420,
            padding=30,
            bgcolor=ft.Colors.WHITE,
            border_radius=16,
            shadow=ft.BoxShadow(blur_radius=20, color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK)),
        )

    def _handle_login(self, _event) -> None:
        success = self._services.auth.login(
            self._username.value.strip(),
            self._password.value,
        )
        if not success:
            self._error.value = "Identifiants invalides."
            self._page.update()
            return
        self._on_success()
