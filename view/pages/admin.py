import customtkinter as ctk

from view import dialogs
from view.theme import GREEN_DARK, GREEN_LIGHT
from view.ui import Table, actions_cell, button, label, page_header, reader_cell, tag
from .base import Page

# ══ 09 – Administration ═══════════════════════════════════════════════════════
ADMIN_COLS = [
    ("Bibliothécaire", 4, 220),
    ("Adresse e-mail", 4, 260),
    ("Rôle", 2, 150),
    ("Dernière connexion", 2, 170),
    ("", 3, 230),
]


class AdminPage(Page):
    def build(self):
        page_header(
            self.body,
            "Administration",
            "Gestion des comptes bibliothécaires",
            actions=[
                lambda p: button(
                    p,
                    "Nouveau bibliothécaire",
                    "prim",
                    "M",
                    icon="+",
                    command=lambda: dialogs.librarian_form(self.app, self.app.refresh),
                )
            ],
        )
        banner = ctk.CTkFrame(self.body, fg_color=GREEN_LIGHT, corner_radius=12)
        banner.pack(fill="x", pady=(20, 20))
        label(
            banner,
            "ⓘ  Cette section est réservée aux administrateurs : ils peuvent créer et gérer "
            "les comptes des bibliothécaires.",
            13,
            GREEN_DARK,
        ).pack(anchor="w", padx=16, pady=12)
        table = Table(self.body, ADMIN_COLS)
        table.pack(fill="x")
        for lib in self.store.librarians:
            table.add_row(
                lambda p, n=lib.full: reader_cell(p, n),
                lib.email,
                lambda p, lib=lib: tag(
                    p,
                    "Administrateur" if lib.is_admin else "Bibliothécaire",
                    "emprunte" if lib.is_admin else "neutre",
                ),
                lib.last_login,
                lambda p, lib=lib: actions_cell(
                    p,
                    lambda q: button(
                        q,
                        "Modifier",
                        "sec",
                        "S",
                        command=lambda: self.app.toast(
                            "Modification de compte : à brancher sur votre base de données."
                        ),
                    ),
                    *(
                        []
                        if lib is self.app.user
                        else [
                            lambda q, lib=lib: button(
                                q,
                                "Supprimer",
                                "dangersoft",
                                "S",
                                command=lambda: self._delete(lib),
                            )
                        ]
                    ),
                ),
            )

    def _delete(self, lib):
        def do():
            self.store.delete_librarian(lib)
            self.app.refresh()

        dialogs.ConfirmDialog(
            self.app,
            "Supprimer le compte",
            f"Supprimer le compte de {lib.full} ?",
            "Supprimer",
            do,
        )
