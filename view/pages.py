"""Écrans 02 à 09 de la maquette."""

import customtkinter as ctk

from view import dialogs, theme
from view.data import TODAY, condition_info, fmt, fr_long
from view.theme import (
    ALT,
    BG,
    BORDER,
    GREEN_DARK,
    GREEN_LIGHT,
    SURFACE,
    TEXT,
    TEXT2,
    WHITE,
)
from view.ui import (
    Field,
    Table,
    actions_cell,
    avatar,
    book_cell,
    button,
    cover,
    label,
    loan_card,
    page_header,
    reader_cell,
    section_title,
    tag,
    trunc,
)


class Page(ctk.CTkScrollableFrame):
    def __init__(self, app, **kw):
        super().__init__(app.content, fg_color=BG, corner_radius=0)
        self.app, self.store = app, app.store
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=40, pady=(32, 40))
        self.build(**kw)

    def build(self, **kw):
        raise NotImplementedError


# ══ 02 – Accueil ══════════════════════════════════════════════════════════════
class HomePage(Page):
    def build(self):
        store = self.store
        label(self.body, f"Bonjour {self.app.user.first}", 30, serif=True).pack(
            anchor="w"
        )
        label(
            self.body,
            f"Résumé de l’activité de la bibliothèque · {fr_long(TODAY)}",
            13,
            TEXT2,
        ).pack(anchor="w")

        def loan_cards(loans, tag_text, kind):
            out = []
            for l in loans:
                book, reader = store.book(l.book_id), store.reader(l.reader_id)
                text = tag_text(l)
                out.append(
                    lambda p, b=book, r=reader, l=l, t=text: loan_card(
                        p,
                        b.title,
                        b.author,
                        r.full,
                        f"Date limite : {fmt(l.due)}",
                        t,
                        kind,
                    )
                )
            return out

        overdue = store.loans_overdue()
        current = store.loans_current()
        self._carousel(
            "Livres en retard",
            len(overdue),
            "retard",
            loan_cards(overdue, lambda l: f"{l.days_late} j de retard", "retard"),
            "loans",
        )
        self._carousel(
            "Livres empruntés",
            len(current),
            "emprunte",
            loan_cards(current, lambda l: "Emprunté", "emprunte"),
            "loans",
        )
        orders = [
            (
                lambda p, o=o: loan_card(
                    p,
                    o.title,
                    o.author,
                    o.publisher,
                    f"Commandé le {fmt(o.ordered)}",
                    "Commandé",
                    "commande",
                )
            )
            for o in store.orders
        ]
        self._carousel("Livres commandés", len(orders), "commande", orders, "orders")

    def _carousel(self, title, count, kind, cards, target):
        head = ctk.CTkFrame(self.body, fg_color="transparent")
        head.pack(fill="x", pady=(26, 10))
        section_title(head, title, count, kind).pack(side="left")
        strip = ctk.CTkScrollableFrame(
            self.body,
            orientation="horizontal",
            height=164,
            fg_color="transparent",
            corner_radius=0,
        )
        scroll = lambda n: strip._parent_canvas.xview_scroll(n, "units")
        button(
            head, "Voir tout", "soft", "S", command=lambda: self.app.show(target)
        ).pack(side="right")
        button(head, "›", "soft", "S", command=lambda: scroll(8), width=32).pack(
            side="right"
        )
        button(head, "‹", "soft", "S", command=lambda: scroll(-8), width=32).pack(
            side="right"
        )
        strip.pack(fill="x")
        if not cards:
            label(strip, "Rien à signaler.", 13, TEXT2).pack(anchor="w", pady=8)
        for make in cards:
            make(strip).pack(side="left", padx=(0, 16))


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
STATES = ["Tous les états", "Neuf", "Bon état", "Usé", "Abîmé", "Hors d’usage"]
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


def _state_cell(parent, cond, text, kind):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    label(f, f"{cond}/10", 13, TEXT).pack(side="left", padx=(0, 8))
    tag(f, text, kind).pack(side="left")
    return f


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


# ══ 07 – Gestion des livres ═══════════════════════════════════════════════════
class BooksPage(Page):
    COLUMNS = 6

    def build(self):
        page_header(
            self.body,
            "Gestion des livres",
            f"{len(self.store.books)} livres au catalogue",
            actions=[
                lambda p: button(
                    p,
                    "Ajouter un livre",
                    "prim",
                    "M",
                    icon="+",
                    command=lambda: dialogs.book_form(self.app, None, self.app.refresh),
                )
            ],
        )
        bar = ctk.CTkFrame(self.body, fg_color="transparent")
        bar.pack(fill="x", pady=(20, 18))
        self.q = Field(
            bar, None, "search", placeholder="Rechercher un livre…", width=300
        )
        self.q.pack(side="left")
        self.kind = ctk.CTkSegmentedButton(
            bar,
            values=["Tous", "BD", "Roman", "Nouvelle"],
            height=40,
            corner_radius=10,
            fg_color=ALT,
            selected_color=GREEN_LIGHT,
            selected_hover_color=GREEN_LIGHT,
            unselected_color=ALT,
            unselected_hover_color=BORDER,
            text_color=GREEN_DARK,
            font=theme.font(13, "bold"),
            command=lambda _v: self.render(),
        )
        self.kind.set("Tous")
        self.kind.pack(side="left", padx=12)
        books = self.store.books
        publishers = ["Tous les éditeurs"] + sorted({b.publisher for b in books})
        authors = ["Tous les auteurs"] + sorted({b.author for b in books})
        self.publisher = Field(bar, None, "list", options=publishers, width=170)
        self.author = Field(bar, None, "list", options=authors, width=170)
        self.state = Field(bar, None, "list", options=STATES, width=150)
        self.avail = Field(
            bar, None, "list", options=["Tous", "Disponibles", "Empruntés"], width=140
        )
        self.q.on_change(self.render)
        for f in (self.publisher, self.author, self.state, self.avail):
            f.pack(side="left", padx=(0, 10))
            f.on_change(self.render)
        self.host = ctk.CTkFrame(self.body, fg_color="transparent")
        self.host.pack(fill="x")
        for c in range(self.COLUMNS):
            self.host.grid_columnconfigure(c, weight=1, uniform="books")
        self.render()

    def _filtered(self):
        q, kind = self.q.get().lower(), self.kind.get()
        pub, auth, st, av = (
            self.publisher.get(),
            self.author.get(),
            self.state.get(),
            self.avail.get(),
        )
        out = []
        for b in self.store.books:
            free = self.store.book_available(b.id)
            if q and q not in f"{b.title} {b.author} {b.publisher}".lower():
                continue
            if kind != "Tous" and b.kind != kind:
                continue
            if pub != "Tous les éditeurs" and b.publisher != pub:
                continue
            if auth != "Tous les auteurs" and b.author != auth:
                continue
            if st != STATES[0] and condition_info(b.condition)[0] != st:
                continue
            if av == "Disponibles" and not free or av == "Empruntés" and free:
                continue
            out.append(b)
        return out

    def render(self):
        for w in self.host.winfo_children():
            w.destroy()
        books = self._filtered()
        if not books:
            label(
                self.host, "Aucun livre ne correspond à ces filtres.", 13, TEXT2
            ).grid(row=0, column=0, sticky="w")
        for i, b in enumerate(books):
            self._card(b).grid(
                row=i // self.COLUMNS,
                column=i % self.COLUMNS,
                padx=8,
                pady=8,
                sticky="nsew",
            )

    def _card(self, b):
        card = ctk.CTkFrame(
            self.host,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
            corner_radius=14,
        )
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=13, pady=13)
        cover(inner, 100, 140, 10).pack(fill="x")
        label(inner, trunc(b.title, 22), 14, TEXT, "bold").pack(
            anchor="w", pady=(10, 0)
        )
        label(inner, trunc(b.publisher, 26), 12, TEXT2).pack(anchor="w")
        label(inner, trunc(b.author, 26), 12, TEXT2).pack(anchor="w")
        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(fill="x", pady=(10, 0))
        text, kind = condition_info(b.condition)
        tag(row, text, kind).pack(side="left")
        from view.ui import icon_button

        icon_button(
            row, "🗑" if False else "✕", "dangersoft", lambda b=b: self._delete(b)
        ).pack(side="right")
        icon_button(
            row,
            "✎",
            "sec",
            lambda b=b: dialogs.book_form(self.app, b, self.app.refresh),
        ).pack(side="right", padx=(0, 6))
        return card

    def _delete(self, book):
        if not self.store.book_available(book.id):
            dialogs.InfoDialog(
                self.app,
                "Suppression impossible",
                "Ce livre est actuellement emprunté. Enregistrez d’abord son retour.",
            )
            return

        def do():
            self.store.delete_book(book)
            self.app.refresh()

        dialogs.ConfirmDialog(
            self.app,
            "Retirer le livre",
            f"Retirer « {book.title} » du catalogue ?",
            "Retirer",
            do,
        )


# ══ 08 – Commandes ════════════════════════════════════════════════════════════
class OrdersPage(Page):
    COLUMNS = 3

    def build(self):
        page_header(
            self.body,
            "Commandes",
            "Commandez de nouveaux livres et suivez leur réception",
        )
        cols = ctk.CTkFrame(self.body, fg_color="transparent")
        cols.pack(fill="x", pady=(20, 0))
        cols.grid_columnconfigure(0, weight=3)
        cols.grid_columnconfigure(1, weight=2, minsize=400)

        left = ctk.CTkFrame(cols, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 24))
        head = ctk.CTkFrame(left, fg_color="transparent")
        head.pack(fill="x", pady=(0, 14))
        label(head, "Catalogue", 20, serif=True).pack(side="left")
        self.q = Field(
            head, None, "search", placeholder="Rechercher dans le catalogue…", width=300
        )
        self.q.pack(side="right")
        self.q.on_change(self.render_catalogue)
        self.grid_host = ctk.CTkFrame(left, fg_color="transparent")
        self.grid_host.pack(fill="x")
        for c in range(self.COLUMNS):
            self.grid_host.grid_columnconfigure(c, weight=1, uniform="cat")

        self.panel = ctk.CTkFrame(
            cols,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
            corner_radius=14,
        )
        self.panel.grid(row=0, column=1, sticky="new")
        self.render_catalogue()
        self.render_orders()

    def render_catalogue(self):
        from view.data import CATALOGUE

        for w in self.grid_host.winfo_children():
            w.destroy()
        q = self.q.get().lower()
        items = [c for c in CATALOGUE if q in " ".join(c).lower()]
        for i, (title, publisher, author) in enumerate(items):
            card = ctk.CTkFrame(
                self.grid_host,
                fg_color=SURFACE,
                border_width=1,
                border_color=BORDER,
                corner_radius=14,
            )
            card.grid(
                row=i // self.COLUMNS,
                column=i % self.COLUMNS,
                padx=8,
                pady=8,
                sticky="nsew",
            )
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=13, pady=13)
            cover(inner, 100, 120, 10).pack(fill="x")
            label(inner, trunc(title, 22), 14, TEXT, "bold").pack(
                anchor="w", pady=(10, 0)
            )
            label(inner, publisher, 12, TEXT2).pack(anchor="w")
            label(inner, author, 12, TEXT2).pack(anchor="w")
            button(
                inner,
                "Commander",
                "prim",
                "S",
                command=lambda t=title, a=author, p=publisher: self.order(t, a, p),
                width=160,
            ).pack(fill="x", pady=(10, 0))

    def order(self, title, author, publisher):
        self.store.add_order(title, author, publisher)
        self.render_orders()
        self.app.toast(f"« {title} » commandé.")

    def receive(self, order):
        self.store.receive_order(order)
        self.render_orders()
        self.app.toast(f"« {order.title} » ajouté aux livres disponibles.")

    def render_orders(self):
        for w in self.panel.winfo_children():
            w.destroy()
        inner = ctk.CTkFrame(self.panel, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=21, pady=21)
        section_title(
            inner, "Commandes en cours", len(self.store.orders), "commande"
        ).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text="Dès qu’un livre est arrivé, appuyez sur « Reçu » : il rejoint "
            "automatiquement la liste des livres disponibles.",
            font=theme.font(12),
            text_color=TEXT2,
            wraplength=360,
            justify="left",
        ).pack(anchor="w", pady=(14, 10))
        if not self.store.orders:
            label(inner, "Aucune commande en cours.", 13, TEXT2).pack(
                anchor="w", pady=10
            )
        for o in self.store.orders:
            ctk.CTkFrame(inner, height=1, fg_color=BORDER).pack(fill="x")
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.pack(fill="x", pady=10)
            cover(row, 40, 56).pack(side="left")
            texts = ctk.CTkFrame(row, fg_color="transparent")
            texts.pack(side="left", padx=12)
            label(texts, trunc(o.title, 24), 13, TEXT, "bold").pack(anchor="w")
            label(texts, trunc(f"{o.publisher} · {o.author}", 34), 12, TEXT2).pack(
                anchor="w"
            )
            label(texts, f"Commandé le {fmt(o.ordered)}", 12, TEXT2).pack(anchor="w")
            button(
                row, "Reçu", "prim", "S", icon="✓", command=lambda o=o: self.receive(o)
            ).pack(side="right")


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
