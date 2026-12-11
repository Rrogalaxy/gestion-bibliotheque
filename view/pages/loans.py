import customtkinter as ctk

from view import dialogs
from view.data import condition_info, fmt
from view.theme import TEXT, TEXT2
from view.ui import (
    Field,
    Table,
    book_cell,
    button,
    label,
    page_header,
    reader_cell,
    section_title,
    tag,
)
from .base import Page
from .common import STATES, _state_cell

# ══ 03 – Emprunts ═════════════════════════════════════════════════════════════
LOAN_COLS = [
    ("Livre", 5, 260),
    ("Lecteur", 3, 170),
    ("Emprunté le", 1, 110),
    ("Date limite", 1, 110),
    ("Statut", 2, 140),
    ("", 1, 90),
]


class LoansPage(Page):
    def build(self):
        page_header(
            self.body,
            "Emprunts",
            "Suivi des prêts en cours et des retards",
            actions=[
                lambda p: button(
                    p,
                    "Historique",
                    "sec",
                    "M",
                    command=lambda: self.app.show("history"),
                ),
                lambda p: button(
                    p,
                    "Nouvel emprunt",
                    "prim",
                    "M",
                    icon="+",
                    command=lambda: dialogs.NewLoanDialog(self.app, self.app.refresh),
                ),
            ],
        )
        self._section("Livres en retard", self.store.loans_overdue(), "retard")
        self._section("Livres empruntés", self.store.loans_current(), "emprunte")

    def _section(self, title, loans, kind):
        section_title(self.body, title, len(loans), kind).pack(
            anchor="w", pady=(26, 10)
        )
        table = Table(self.body, LOAN_COLS)
        table.pack(fill="x")
        if not loans:
            table.add_message("Aucun livre dans cette liste.")
        for l in loans:
            book, reader = self.store.book(l.book_id), self.store.reader(l.reader_id)
            status = (
                (f"Retard · {l.days_late} j", "retard")
                if l.overdue
                else ("En cours", "emprunte")
            )
            table.add_row(
                lambda p, b=book: book_cell(p, b),
                lambda p, r=reader: reader_cell(p, r.full),
                fmt(l.borrowed),
                fmt(l.due),
                lambda p, s=status: tag(p, *s),
                lambda p, l=l: button(
                    p,
                    "Rendre",
                    "sec",
                    "S",
                    command=lambda: dialogs.ReturnDialog(self.app, l, self.app.refresh),
                ),
            )


# ══ 04 – Historique des emprunts ══════════════════════════════════════════════
HIST_COLS = [
    ("Livre", 5, 240),
    ("Lecteur", 3, 170),
    ("Emprunté le", 1, 110),
    ("Rendu le", 1, 110),
    ("État au retour", 2, 170),
    ("Statut", 2, 140),
]
STATUSES = ["Tous les statuts", "Rendu", "Rendu en retard"]
PER_PAGE = 7


class HistoryPage(Page):
    def build(self):
        page_header(
            self.body,
            "Historique des emprunts",
            "Tous les livres empruntés puis rendus",
            back=("Retour aux emprunts", lambda: self.app.show("loans")),
        )
        bar = ctk.CTkFrame(self.body, fg_color="transparent")
        bar.pack(fill="x", pady=(20, 18))
        self.q = Field(
            bar,
            None,
            "search",
            placeholder="Rechercher un livre ou un lecteur…",
            width=420,
        )
        self.state = Field(bar, None, "list", options=STATES, width=220)
        self.status = Field(bar, None, "list", options=STATUSES, width=190)
        for i, f in enumerate((self.q, self.state, self.status)):
            f.pack(side="left", padx=(0 if i == 0 else 12, 0))
            f.on_change(self._filters_changed)
        self.host = ctk.CTkFrame(self.body, fg_color="transparent")
        self.host.pack(fill="x")
        self.page_idx = 0
        self.render()

    def _filters_changed(self):
        self.page_idx = 0
        self.render()

    def _rows(self):
        q, st, su = self.q.get().lower(), self.state.get(), self.status.get()
        out = []
        for l in self.store.loans_returned():
            book, reader = self.store.book(l.book_id), self.store.reader(l.reader_id)
            if q and q not in f"{book.title} {book.author} {reader.full}".lower():
                continue
            if st != STATES[0] and condition_info(l.condition_back)[0] != st:
                continue
            if (
                su == "Rendu"
                and l.was_late
                or su == "Rendu en retard"
                and not l.was_late
            ):
                continue
            out.append(l)
        return out

    def render(self):
        for w in self.host.winfo_children():
            w.destroy()
        rows = self._rows()
        total = len(rows)
        self.page_idx = min(self.page_idx, max(0, (total - 1) // PER_PAGE))
        start = self.page_idx * PER_PAGE
        chunk = rows[start : start + PER_PAGE]
        table = Table(self.host, HIST_COLS)
        table.pack(fill="x")
        if not chunk:
            table.add_message("Aucun emprunt ne correspond à votre recherche.")
        for l in chunk:
            book, reader = self.store.book(l.book_id), self.store.reader(l.reader_id)
            text, kind = condition_info(l.condition_back)
            table.add_row(
                lambda p, b=book: book_cell(p, b),
                lambda p, r=reader: reader_cell(p, r.full),
                fmt(l.borrowed),
                fmt(l.returned),
                lambda p, c=l.condition_back, t=text, k=kind: _state_cell(p, c, t, k),
                lambda p, late=l.was_late: tag(
                    p, *(("Rendu en retard", "retard") if late else ("Rendu", "dispo"))
                ),
            )
        foot = ctk.CTkFrame(self.host, fg_color="transparent")
        foot.pack(fill="x", pady=(16, 0))
        a, b = (start + 1 if total else 0), min(start + PER_PAGE, total)
        label(foot, f"Affichage de {a} à {b} sur {total} emprunts", 12, TEXT2).pack(
            side="left"
        )
        nxt = button(foot, "Suivant", "sec", "S", command=lambda: self._go(1))
        prev = button(foot, "Précédent", "sec", "S", command=lambda: self._go(-1))
        nxt.pack(side="right")
        prev.pack(side="right", padx=(0, 8))
        if self.page_idx == 0:
            prev.configure(state="disabled")
        if start + PER_PAGE >= total:
            nxt.configure(state="disabled")

    def _go(self, delta):
        self.page_idx += delta
        self.render()
