import customtkinter as ctk

from view.data import TODAY, fmt, fr_long
from view.theme import TEXT2
from view.ui import button, label, loan_card, section_title
from .base import Page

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
