import customtkinter as ctk

from view import theme
from view.data import fmt
from view.theme import BORDER, SURFACE, TEXT, TEXT2
from view.ui import cover, label, page_header, section_title, trunc
from .base import Page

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
        for w in self.grid_host.winfo_children():
            w.destroy()
        label(
            self.grid_host,
            "Aucune suggestion de commande disponible.",
            13,
            TEXT2,
        ).grid(row=0, column=0, sticky="w")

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
