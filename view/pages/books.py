import customtkinter as ctk

from controller.books import getAllBooks
from view import dialogs, theme
from view.data import Book as InterfaceBook, condition_info
from view.theme import ALT, BORDER, GREEN_DARK, GREEN_LIGHT, SURFACE, TEXT, TEXT2
from view.ui import Field, Table, button, cover, label, page_header, tag, trunc
from .base import Page
from .common import STATES

# ══ 07 – Gestion des livres ═══════════════════════════════════════════════════
class BooksPage(Page):
    COLUMNS = 6

    def build(self):
        self.books = [
            InterfaceBook(
                record["id"],
                record["title"],
                record["author"],
                record["publisher"],
                record["kind"],
                record["condition"],
            )
            for record in getAllBooks()
        ]
        page_header(
            self.body,
            "Gestion des livres",
            f"{len(self.books)} livres au catalogue",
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
        publishers = ["Tous les éditeurs"] + sorted(
            {book.publisher for book in self.books}
        )
        authors = ["Tous les auteurs"] + sorted({book.author for book in self.books})
        self.kind = ctk.CTkSegmentedButton(
            bar,
            values=["Tous"] + sorted({book.kind for book in self.books}),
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
        for b in self.books:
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
