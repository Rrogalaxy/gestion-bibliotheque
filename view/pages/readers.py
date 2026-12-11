import customtkinter as ctk

from view import dialogs
from view.data import condition_info, fmt, fr_long
from view.theme import BORDER, SURFACE, TEXT, TEXT2
from view.ui import (
    Field,
    Table,
    actions_cell,
    avatar,
    book_cell,
    button,
    label,
    page_header,
    reader_cell,
    section_title,
    tag,
)
from .base import Page
from .common import _state_cell

# ══ 05 – Lecteurs ═════════════════════════════════════════════════════════════
READER_COLS = [
    ("Lecteur", 3, 190),
    ("Adresse e-mail", 3, 200),
    ("Adresse de facturation", 3, 220),
    ("En cours", 1, 80),
    ("", 4, 330),
]


class ReadersPage(Page):
    def build(self):
        page_header(
            self.body,
            "Lecteurs",
            f"{len(self.store.readers)} lecteurs inscrits",
            actions=[
                lambda p: button(
                    p,
                    "Nouveau lecteur",
                    "prim",
                    "M",
                    icon="+",
                    command=lambda: dialogs.reader_form(
                        self.app, None, self.app.refresh
                    ),
                )
            ],
        )
        self.q = Field(
            self.body, None, "search", placeholder="Rechercher un lecteur…", width=460
        )
        self.q.pack(anchor="w", pady=(20, 18))
        self.q.on_change(self.render)
        self.host = ctk.CTkFrame(self.body, fg_color="transparent")
        self.host.pack(fill="x")
        self.render()

    def render(self):
        for w in self.host.winfo_children():
            w.destroy()
        q = self.q.get().lower()
        table = Table(self.host, READER_COLS)
        table.pack(fill="x")
        found = [r for r in self.store.readers if q in f"{r.full} {r.email}".lower()]
        if not found:
            table.add_message("Aucun lecteur trouvé.")
        for r in found:
            table.add_row(
                lambda p, r=r: reader_cell(p, r.full),
                r.email,
                r.address,
                str(self.store.active_count(r.id)),
                lambda p, r=r: actions_cell(
                    p,
                    lambda q: button(
                        q,
                        "Historique",
                        "sec",
                        "S",
                        command=lambda: self.app.show("reader", reader_id=r.id),
                    ),
                    lambda q: button(
                        q,
                        "Modifier",
                        "sec",
                        "S",
                        command=lambda: dialogs.reader_form(
                            self.app, r, self.app.refresh
                        ),
                    ),
                    lambda q: button(
                        q,
                        "Supprimer",
                        "dangersoft",
                        "S",
                        command=lambda: delete_reader(self.app, r),
                    ),
                ),
            )


def delete_reader(app, reader, after=None):
    if app.store.active_count(reader.id):
        dialogs.InfoDialog(
            app,
            "Suppression impossible",
            f"{reader.full} a encore des livres en cours d’emprunt. "
            "Enregistrez d’abord leur retour.",
        )
        return

    def do():
        app.store.delete_reader(reader)
        (after or app.refresh)()

    dialogs.ConfirmDialog(
        app,
        "Supprimer le lecteur",
        f"Supprimer {reader.full} et son historique ?",
        "Supprimer",
        do,
    )


# ══ 06 – Fiche lecteur ════════════════════════════════════════════════════════
FILE_COLS = [
    ("Livre", 4, 220),
    ("Emprunté le", 1, 100),
    ("Date limite", 1, 100),
    ("Rendu le", 1, 100),
    ("État au retour", 2, 160),
    ("Statut", 2, 130),
]


class ReaderPage(Page):
    def build(self, reader_id):
        r = self.store.reader(reader_id)
        page_header(
            self.body,
            r.full,
            f"Lecteur depuis le {r.since.day} {fr_long(r.since).split()[2]} {r.since.year}",
            back=("Retour aux lecteurs", lambda: self.app.show("readers")),
        )
        cols = ctk.CTkFrame(self.body, fg_color="transparent")
        cols.pack(fill="x", pady=(20, 0))
        cols.grid_columnconfigure(0, minsize=400)
        cols.grid_columnconfigure(1, weight=1)

        card = ctk.CTkFrame(
            cols,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
            corner_radius=14,
            width=400,
        )
        card.grid(row=0, column=0, sticky="n")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=25, pady=25, fill="x")
        ident = ctk.CTkFrame(inner, fg_color="transparent")
        ident.pack(anchor="w")
        avatar(ident, r.full, 64).pack(side="left")
        names = ctk.CTkFrame(ident, fg_color="transparent")
        names.pack(side="left", padx=16)
        label(names, r.full, 20, serif=True).pack(anchor="w")
        active, late = self.store.active_count(r.id), self.store.overdue_count(r.id)
        label(
            names,
            f"{active} emprunt{'s' if active > 1 else ''} en cours · {late} en retard",
            12,
            TEXT2,
        ).pack(anchor="w")
        for title, value in [
            ("Prénom", r.first),
            ("Nom", r.last),
            ("Adresse e-mail", r.email),
            ("Adresse de facturation", r.address),
        ]:
            label(inner, title, 12, TEXT2).pack(anchor="w", pady=(18, 0))
            label(inner, value, 14, TEXT).pack(anchor="w")
        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(anchor="w", pady=(24, 0))
        button(
            row,
            "Modifier",
            "sec",
            "M",
            command=lambda: dialogs.reader_form(self.app, r, self.app.refresh),
        ).pack(side="left")
        button(
            row,
            "Supprimer",
            "dangersoft",
            "M",
            command=lambda: delete_reader(
                self.app, r, after=lambda: self.app.show("readers")
            ),
        ).pack(side="left", padx=(10, 0))

        right = ctk.CTkFrame(cols, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(24, 0))
        loans = self.store.loans_of_reader(r.id)
        section_title(right, "Historique des emprunts", len(loans)).pack(
            anchor="w", pady=(0, 10)
        )
        table = Table(right, FILE_COLS)
        table.pack(fill="x")
        if not loans:
            table.add_message("Ce lecteur n’a encore rien emprunté.")
        for l in loans:
            book = self.store.book(l.book_id)
            if l.active:
                status = ("Retard", "retard") if l.overdue else ("En cours", "emprunte")
                state_cell = "—"
            else:
                status = (
                    ("Rendu en retard", "retard") if l.was_late else ("Rendu", "dispo")
                )
                text, kind = condition_info(l.condition_back)
                state_cell = lambda p, c=l.condition_back, t=text, k=kind: _state_cell(
                    p, c, t, k
                )
            table.add_row(
                lambda p, b=book: book_cell(p, b),
                fmt(l.borrowed),
                fmt(l.due),
                fmt(l.returned),
                state_cell,
                lambda p, s=status: tag(p, *s),
            )
