"""Point d'entrée : python app.py"""

from tkinter import PhotoImage

import customtkinter as ctk

from controller.auth import getAllLibrarians
from view import dialogs, theme
from view.data import TODAY, Store
from view.data import Librarian as StoreLibrarian
from view.pages import (
    AdminPage,
    BooksPage,
    HistoryPage,
    HomePage,
    LoansPage,
    OrdersPage,
    ReaderPage,
    ReadersPage,
)
from view.theme import ALT, BG, BORDER, GREEN_DARK, GREEN_LIGHT, SURFACE, TEXT, TEXT2
from view.ui import avatar, button, clickable, label, tag

PAGES = {
    "home": HomePage,
    "loans": LoansPage,
    "history": HistoryPage,
    "readers": ReadersPage,
    "reader": ReaderPage,
    "books": BooksPage,
    "orders": OrdersPage,
    "admin": AdminPage,
}
# page affichée → onglet actif dans la barre du haut
NAV_OF = {
    "loans": "loans",
    "history": "loans",
    "readers": "readers",
    "reader": "readers",
    "books": "books",
    "orders": "orders",
}
NAV_ITEMS = [
    ("loans", "Emprunts"),
    ("readers", "Lecteurs"),
    ("books", "Gestion des livres"),
    ("orders", "Commandes"),
]

icon = PhotoImage(file="library_icon.png")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        theme.init_fonts()
        self.title("Bibliothèque")
        self.geometry("1440x900")
        self.minsize(1200, 760)
        self.configure(fg_color=BG)
        self.iconphoto(False, icon)
        self.store = Store()
        self.user = None
        self.topbar = None
        self.menu = None
        self.page = None
        self._current = None
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content.grid(row=1, column=0, sticky="nsew")
        self.bind("<Button-1>", self._click_outside_menu, add="+")
        self.show_profiles()

    # ── navigation ────────────────────────────────────────────────────────────
    def _clear(self):
        self.close_menu()
        if self.page is not None:
            self.page.destroy()
            self.page = None

    def show_profiles(self):
        self._clear()
        self.user = None
        if self.topbar is not None:
            self.topbar.destroy()
            self.topbar = None
        self.page = ProfilePage(self)
        self.page.pack(fill="both", expand=True)

    def show(self, name, **kw):
        self._clear()
        self._current = (name, kw)
        if self.topbar is not None:
            self.topbar.destroy()
        self.topbar = TopBar(self, NAV_OF.get(name))
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.page = PAGES[name](self, **kw)
        self.page.pack(fill="both", expand=True)

    def refresh(self):
        if self._current:
            self.show(self._current[0], **self._current[1])

    def login(self, user):
        self.user = user
        user.last_login = "Aujourd’hui"
        self.show("home")

    # ── menu profil ───────────────────────────────────────────────────────────
    def toggle_menu(self):
        if self.menu is not None:
            self.close_menu()
            return
        user = self.user
        self.menu = ctk.CTkFrame(
            self,
            width=280,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
            corner_radius=14,
        )
        m = self.menu
        ident = ctk.CTkFrame(m, fg_color="transparent")
        ident.pack(fill="x", padx=21, pady=(18, 12))
        avatar(ident, user.full, 40, palette=0).pack(side="left")
        t = ctk.CTkFrame(ident, fg_color="transparent")
        t.pack(side="left", padx=12)
        label(t, user.full, 13, TEXT, "bold").pack(anchor="w")
        label(t, user.email, 12, TEXT2).pack(anchor="w")
        ctk.CTkFrame(m, height=1, fg_color=BORDER).pack(fill="x", padx=9)

        def item(text, cmd, badge=None, color=TEXT):
            row = ctk.CTkFrame(m, fg_color="transparent")
            row.pack(fill="x", padx=9, pady=2)
            b = ctk.CTkButton(
                row,
                text=text,
                anchor="w",
                height=40,
                corner_radius=10,
                fg_color="transparent",
                hover_color=ALT,
                text_color=color,
                font=theme.font(13),
                command=lambda: (self.close_menu(), cmd()),
            )
            b.pack(fill="x")
            if badge:
                tag(row, badge, "emprunte").place(relx=1.0, x=-12, rely=0.5, anchor="e")

        item("Mes informations", lambda: dialogs.my_info_form(self, self.refresh))
        if user.is_admin:
            item("Administration", lambda: self.show("admin"), badge="Admin")
        ctk.CTkFrame(m, height=1, fg_color=BORDER).pack(fill="x", padx=9, pady=(2, 0))
        item("Se déconnecter", self.show_profiles, color=theme.RED)
        ctk.CTkFrame(m, height=6, fg_color="transparent").pack()
        m.place(relx=1.0, x=-40, y=64, anchor="ne")
        m.lift()

    def close_menu(self):
        if self.menu is not None:
            self.menu.destroy()
            self.menu = None

    def _click_outside_menu(self, event):
        if self.menu is None:
            return
        w = event.widget
        while w is not None:
            if w is self.menu or w is getattr(self.topbar, "profile_btn", None):
                return
            w = getattr(w, "master", None)
        self.close_menu()

    # ── notification légère ───────────────────────────────────────────────────
    def toast(self, text, ms=2800):
        frame = ctk.CTkFrame(self, fg_color=GREEN_DARK, corner_radius=12)
        label(frame, text, 13, "#ffffff").pack(padx=18, pady=12)
        frame.place(relx=0.5, rely=0.96, anchor="s")
        frame.lift()
        self.after(ms, frame.destroy)


# ══ 01 – Sélection du profil ══════════════════════════════════════════════════
class ProfilePage(ctk.CTkFrame):
    PALETTES = [0, 1, 2, 3, 0]

    def __init__(self, app):
        super().__init__(app.content, fg_color=BG, corner_radius=0)
        self.app = app
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.46, anchor="center")

        logo = ctk.CTkFrame(
            center,
            width=72,
            height=72,
            corner_radius=16,
            fg_color=ALT,
            border_width=1,
            border_color=BORDER,
        )
        logo.pack_propagate(False)
        logo.pack()
        label(logo, "Logo", 13, TEXT2, anchor="center").place(
            relx=0.5, rely=0.5, anchor="center"
        )
        label(center, "Qui êtes-vous ?", 36, serif=True, anchor="center").pack(
            pady=(14, 0)
        )
        label(
            center,
            "Sélectionnez votre profil pour accéder à la bibliothèque",
            16,
            TEXT2,
            anchor="center",
        ).pack(pady=(4, 36))

        row = ctk.CTkFrame(center, fg_color="transparent")
        row.pack()
        app.store.librarians = [
            StoreLibrarian(
                user.id,
                user.firstname,
                user.lastname,
                user.email,
                user.role,
                "Administrateur" if user.role == "admin" else "Bibliothécaire",
                "",
            )
            for user in getAllLibrarians()
        ]
        for i, user in enumerate(app.store.librarians):
            self._card(row, user, self.PALETTES[i % 5]).pack(
                side="left", padx=12, anchor="n"
            )

    def _card(self, parent, user, palette):
        card = ctk.CTkFrame(
            parent,
            width=196,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
            corner_radius=18,
        )
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=24, pady=24)
        avatar(inner, user.full, 88, palette=palette).pack()
        label(inner, user.full, 16, TEXT, "bold", anchor="center").pack(pady=(14, 0))
        label(inner, user.title, 13, TEXT2, anchor="center").pack()
        if user.is_admin:
            tag(inner, "Admin", "emprunte").pack(pady=(14, 0))
        card.bind("<Enter>", lambda _e: card.configure(border_color=theme.GREEN))
        card.bind("<Leave>", lambda _e: card.configure(border_color=BORDER))
        clickable(
            card,
            lambda u=user: dialogs.PasswordDialog(
                self.app, u, lambda: self.app.login(u)
            ),
        )
        return card


# ══ Barre du haut (composant TopBar) ══════════════════════════════════════════
class TopBar(ctk.CTkFrame):
    def __init__(self, app, active=None):
        super().__init__(app, fg_color=SURFACE, height=72, corner_radius=0)
        self.app = app
        self.pack_propagate(False)
        ctk.CTkFrame(self, height=1, fg_color=BORDER, corner_radius=0).pack(
            side="bottom", fill="x"
        )
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="both", expand=True, padx=40)

        logo = ctk.CTkFrame(
            bar,
            width=40,
            height=40,
            corner_radius=10,
            fg_color=ALT,
            border_width=1,
            border_color=BORDER,
        )
        logo.pack_propagate(False)
        logo.pack(side="left")
        label(logo, "Logo", 11, TEXT2, anchor="center").place(
            relx=0.5, rely=0.5, anchor="center"
        )
        clickable(logo, lambda: app.show("home"))

        for key, text in NAV_ITEMS:
            on = key == active
            ctk.CTkButton(
                bar,
                text=text,
                height=36,
                corner_radius=10,
                width=theme.font(14, "bold").measure(text) + 36,
                fg_color=GREEN_LIGHT if on else "transparent",
                hover_color=GREEN_LIGHT if on else ALT,
                text_color=GREEN_DARK if on else TEXT2,
                font=theme.font(14, "bold" if on else "normal"),
                command=lambda k=key: app.show(k),
            ).pack(side="left", padx=(24 if key == "loans" else 4, 0))

        user = app.user
        self.profile_btn = ctk.CTkFrame(
            bar, fg_color=SURFACE, border_width=1, border_color=BORDER, corner_radius=12
        )
        self.profile_btn.pack(side="right")
        avatar(self.profile_btn, user.full, 32, palette=0).pack(
            side="left", padx=(10, 8), pady=8
        )
        t = ctk.CTkFrame(self.profile_btn, fg_color="transparent")
        t.pack(side="left")
        label(t, user.full, 13, TEXT, "bold").pack(anchor="w")
        label(t, user.title, 11, TEXT2).pack(anchor="w")
        label(self.profile_btn, "⌄", 14, TEXT2).pack(side="left", padx=(10, 12))
        clickable(self.profile_btn, app.toggle_menu)
