from typing import Callable

import flet as ft


class UiComponents:
    PRIMARY = "#1B5E20"
    SECONDARY = "#2E7D32"
    ACCENT = "#FF8F00"
    BG = "#F5F7FA"

    @staticmethod
    def section_title(text: str) -> ft.Text:
        return ft.Text(text, size=22, weight=ft.FontWeight.BOLD, color=UiComponents.PRIMARY)

    @staticmethod
    def snack(page: ft.Page, message: str, success: bool = True) -> None:
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message),
            bgcolor=UiComponents.SECONDARY if success else ft.Colors.ERROR,
        )
        page.snack_bar.open = True
        page.update()

    @staticmethod
    def text_field(label: str, value: str = "", password: bool = False, multiline: bool = False) -> ft.TextField:
        return ft.TextField(
            label=label,
            value=value,
            password=password,
            can_reveal_password=password,
            multiline=multiline,
            min_lines=3 if multiline else 1,
            max_lines=6 if multiline else None,
            border_radius=8,
            expand=not multiline,
        )

    @staticmethod
    def dropdown(label: str, options: list[str], value: str | None = None) -> ft.Dropdown:
        return ft.Dropdown(
            label=label,
            value=value,
            options=[ft.dropdown.Option(key=item, text=item) for item in options],
            border_radius=8,
            expand=True,
        )

    @staticmethod
    def primary_button(text: str, on_click) -> ft.ElevatedButton:
        return ft.ElevatedButton(
            text,
            on_click=on_click,
            bgcolor=UiComponents.PRIMARY,
            color=ft.Colors.WHITE,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
        )

    @staticmethod
    def confirm_dialog(page: ft.Page, title: str, message: str, on_confirm: Callable[[], None]) -> None:
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[
                ft.TextButton("Annuler", on_click=lambda e: page.pop_dialog()),
                ft.ElevatedButton(
                    "Confirmer",
                    on_click=lambda e: (page.pop_dialog(), on_confirm()),
                    bgcolor=ft.Colors.ERROR,
                    color=ft.Colors.WHITE,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.show_dialog(dialog)

    @staticmethod
    def data_table(
        columns: list[str],
        rows: list[list[str]],
        row_ids: list[int] | None = None,
        on_edit: Callable[[int], None] | None = None,
        on_delete: Callable[[int], None] | None = None,
    ) -> ft.DataTable:
        data_rows = []
        for idx, row in enumerate(rows):
            cells = [ft.DataCell(ft.Text(cell)) for cell in row]
            
            # Add action buttons if handlers provided
            if on_edit or on_delete:
                action_controls = []
                # Use actual ID if provided, otherwise use index
                item_id = row_ids[idx] if row_ids and idx < len(row_ids) else idx
                if on_edit:
                    action_controls.append(
                        ft.IconButton(
                            icon=ft.Icons.EDIT,
                            icon_size=18,
                            icon_color=ft.Colors.BLUE,
                            tooltip="Modifier",
                            on_click=lambda e, i=item_id: on_edit(i),
                        )
                    )
                if on_delete:
                    action_controls.append(
                        ft.IconButton(
                            icon=ft.Icons.DELETE,
                            icon_size=18,
                            icon_color=ft.Colors.RED,
                            tooltip="Supprimer",
                            on_click=lambda e, i=item_id: on_delete(i),
                        )
                    )
                cells.append(ft.DataCell(ft.Row(action_controls, spacing=4)))
            
            data_rows.append(ft.DataRow(cells=cells))
        
        # Add Actions column header if needed
        col_headers = [ft.DataColumn(ft.Text(col, weight=ft.FontWeight.BOLD)) for col in columns]
        if on_edit or on_delete:
            col_headers.append(ft.DataColumn(ft.Text("Actions", weight=ft.FontWeight.BOLD)))
        
        table = ft.DataTable(
            columns=col_headers,
            rows=data_rows,
            border=ft.Border.all(width=1, color=ft.Colors.GREY_300),
            border_radius=8,
        )
        return ft.Container(content=table, bgcolor=ft.Colors.WHITE, padding=8, border_radius=8)
