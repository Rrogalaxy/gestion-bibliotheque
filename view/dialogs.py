"""Pop-ups de la maquette (mot de passe, nouvel emprunt, retour d'un livre, etc.)."""

import customtkinter as ctk

from controller.auth import verifyPassword
from view import theme
from view.data import OUT_OF_SERVICE_MAX, TODAY, condition_info, fmt, parse_date
from view.theme import (
    ALT,
    BG,
    BORDER,
    GREEN,
    GREEN_LIGHT,
    RED,
    RED_LIGHT,
    SURFACE,
    TEXT,
    TEXT2,
    WHITE,
)
from view.ui import Field, avatar, button, cover, label, tag, trunc


# ══ Base ══════════════════════════════════════════════════════════════════════
class Modal(ctk.CTkToplevel):
    def __init__(
        self, app, title, subtitle=None, width=560, header=True, closable=True
    ):
        super().__init__(app)
        self.app = app
        self.store = app.store
        self._width = width
        self.withdraw()
        self.title(title)
        self.configure(fg_color=SURFACE)
        self.resizable(False, False)
        self.transient(app)
        self.bind("<Escape>", lambda _e: self.close())
        self.protocol("WM_DELETE_WINDOW", self.close)

        if header:
            head = ctk.CTkFrame(self, fg_color="transparent")
            head.pack(fill="x", padx=28, pady=(20, 16))
            titles = ctk.CTkFrame(head, fg_color="transparent")
            titles.pack(side="left")
            label(titles, title, 20, serif=True).pack(anchor="w")
            if subtitle:
                label(titles, subtitle, 13, TEXT2).pack(anchor="w")
            if closable:
                ctk.CTkButton(
                    head,
                    text="✕",
                    width=36,
                    height=36,
                    corner_radius=10,
                    fg_color="transparent",
                    hover_color=ALT,
                    text_color=TEXT2,
                    font=theme.font(14, "bold"),
                    command=self.close,
                ).pack(side="right", anchor="n")
            ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x")
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=28, pady=24)

    def add_footer(self, buttons):
        """buttons = [(texte, type, commande), …] de gauche à droite, alignés à droite."""
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x")
        foot = ctk.CTkFrame(self, fg_color="transparent")
        foot.pack(fill="x", padx=28, pady=19)
        made = []
        for text, kind, cmd in reversed(buttons):
            b = button(foot, text, kind, "M", command=cmd)
            b.pack(side="right", padx=(12, 0))
            made.append(b)
        return list(reversed(made))

    def show(self):
        self.update_idletasks()
        h = self.winfo_reqheight()
        x = self.app.winfo_rootx() + (self.app.winfo_width() - self._width) // 2
        y = self.app.winfo_rooty() + (self.app.winfo_height() - h) // 2
        self.geometry(f"{self._width}x{h}+{max(x, 0)}+{max(y, 0)}")
        self.deiconify()
        self.lift()
        self.after(120, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.focus_force()
        except Exception:
            pass

    def fit(self):
        self.update_idletasks()
        self.geometry(f"{self._width}x{self.winfo_reqheight()}")

    def close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()


# ══ Connexion ═════════════════════════════════════════════════════════════════
class PasswordDialog(Modal):
    def __init__(self, app, user, on_success):
        super().__init__(
            app, "Connexion", "Entrez votre mot de passe pour continuer", 460
        )
        self.user, self.on_success = user, on_success
        box = ctk.CTkFrame(
            self.body,
            fg_color=BG,
            border_width=1,
            border_color=BORDER,
            corner_radius=14,
        )
        box.pack(fill="x")
        avatar(box, user.full, 52, palette=0 if user.is_admin else 1).pack(
            side="left", padx=14, pady=14
        )
        texts = ctk.CTkFrame(box, fg_color="transparent")
        texts.pack(side="left")
        label(texts, user.full, 15, TEXT, "bold").pack(anchor="w")
        label(texts, user.title, 13, TEXT2).pack(anchor="w")
        self.field = Field(self.body, "Mot de passe", "password", placeholder="••••")
        self.field.pack(fill="x", pady=(18, 0))
        self.add_footer(
            [("Annuler", "sec", self.close), ("Se connecter", "prim", self.submit)]
        )
        self.bind("<Return>", lambda _e: self.submit())
        self.show()
        self.after(200, self.field.focus)

    def submit(self):
        if verifyPassword(self.field.get(), self.user.id):
            self.close()
            self.on_success()
        else:
            self.close()
            WrongPasswordDialog(self.app, self.user, self.on_success)


class WrongPasswordDialog(Modal):
    def __init__(self, app, user, on_success):
        super().__init__(app, "Mot de passe incorrect", width=420, header=False)
        self.user, self.on_success = user, on_success
        circle = ctk.CTkFrame(
            self.body, width=56, height=56, corner_radius=28, fg_color=RED_LIGHT
        )
        circle.pack_propagate(False)
        circle.pack(pady=(8, 16))
        ctk.CTkLabel(
            circle, text="!", font=theme.font(26, "bold"), text_color=RED
        ).place(relx=0.5, rely=0.5, anchor="center")
        label(
            self.body, "Mot de passe incorrect", 20, serif=True, anchor="center"
        ).pack()
        ctk.CTkLabel(
            self.body,
            text=f"Le mot de passe saisi ne correspond pas au profil de "
            f"{user.full}. Veuillez réessayer.",
            font=theme.font(14),
            text_color=TEXT2,
            wraplength=340,
            justify="center",
        ).pack(pady=(8, 20))
        button(
            self.body, "Réessayer", "prim", "M", command=self.retry, width=362
        ).pack()
        self.bind("<Return>", lambda _e: self.retry())
        self.show()

    def retry(self):
        self.close()
        PasswordDialog(self.app, self.user, self.on_success)


# ══ Formulaire générique (mes informations, lecteur, livre, bibliothécaire) ═══
class FormDialog(Modal):
    """rows = [[{key,label,kind,value,placeholder,options,optional}, …], …]"""

    def __init__(
        self, app, title, subtitle, rows, submit_text, on_save, width=560, top=None
    ):
        super().__init__(app, title, subtitle, width)
        self.on_save = on_save
        if top:
            top(self.body)
        self.fields = {}
        for row in rows:
            rf = ctk.CTkFrame(self.body, fg_color="transparent")
            rf.pack(fill="x", pady=(0, 18))
            for i, spec in enumerate(row):
                fld = Field(
                    rf,
                    spec["label"],
                    spec.get("kind", "text"),
                    spec.get("value", ""),
                    spec.get("placeholder", ""),
                    spec.get("options"),
                )
                fld.pack(
                    side="left", fill="x", expand=True, padx=(0 if i == 0 else 16, 0)
                )
                self.fields[spec["key"]] = (fld, spec.get("optional", False))
        self.error = label(self.body, "", 12, RED)
        self.error.pack(anchor="w")
        self.add_footer(
            [("Annuler", "sec", self.close), (submit_text, "prim", self.submit)]
        )
        self.show()

    def submit(self):
        values = {k: f.get() for k, (f, _opt) in self.fields.items()}
        if any(not values[k] for k, (_f, opt) in self.fields.items() if not opt):
            self.error.configure(text="Veuillez remplir tous les champs.")
            return
        try:
            self.on_save(values)
        except ValueError as exc:
            self.error.configure(text=str(exc))
            return
        self.close()


def reader_form(app, reader=None, on_done=None):
    def save(v):
        if reader:
            app.store.update_reader(
                reader,
                first=v["first"],
                last=v["last"],
                email=v["email"],
                address=v["address"],
            )
        else:
            app.store.add_reader(v["first"], v["last"], v["email"], v["address"])
        if on_done:
            on_done()

    r = reader
    FormDialog(
        app,
        "Modifier le lecteur" if r else "Nouveau lecteur",
        "Informations du lecteur",
        [
            [
                dict(key="first", label="Prénom", value=r.first if r else ""),
                dict(key="last", label="Nom", value=r.last if r else ""),
            ],
            [dict(key="email", label="Adresse e-mail", value=r.email if r else "")],
            [
                dict(
                    key="address",
                    label="Adresse de facturation",
                    value=r.address if r else "",
                )
            ],
        ],
        "Enregistrer" if r else "Créer le lecteur",
        save,
    )


def book_form(app, book=None, on_done=None):
    def save(v):
        if book:
            book.title, book.author, book.publisher = (
                v["title"],
                v["author"],
                v["publisher"],
            )
            book.kind, book.condition = v["kind"], int(v["condition"])
        else:
            app.store.add_book(
                v["title"], v["author"], v["publisher"], v["kind"], int(v["condition"])
            )
        if on_done:
            on_done()

    b = book
    FormDialog(
        app,
        "Modifier le livre" if b else "Ajouter un livre",
        "Informations du catalogue",
        [
            [dict(key="title", label="Titre", value=b.title if b else "")],
            [
                dict(key="author", label="Auteur", value=b.author if b else ""),
                dict(key="publisher", label="Éditeur", value=b.publisher if b else ""),
            ],
            [
                dict(
                    key="kind",
                    label="Type",
                    kind="list",
                    options=["Roman", "BD", "Nouvelle"],
                    value=b.kind if b else "Roman",
                ),
                dict(
                    key="condition",
                    label="État (1 à 10)",
                    kind="list",
                    options=[str(i) for i in range(10, 0, -1)],
                    value=str(b.condition) if b else "10",
                ),
            ],
        ],
        "Enregistrer" if b else "Ajouter",
        save,
    )


def librarian_form(app, on_done=None):
    def save(v):
        if "@" not in v["email"]:
            raise ValueError("Adresse e-mail invalide.")
        role = "admin" if v["role"] == "Administrateur" else "librarian"
        app.store.add_librarian(v["first"], v["last"], v["email"], role, v["password"])
        if on_done:
            on_done()

    FormDialog(
        app,
        "Nouveau bibliothécaire",
        "Réservé aux administrateurs",
        [
            [dict(key="first", label="Prénom"), dict(key="last", label="Nom")],
            [dict(key="email", label="Adresse e-mail")],
            [
                dict(key="password", label="Mot de passe", kind="password"),
                dict(
                    key="role",
                    label="Rôle",
                    kind="list",
                    options=["Bibliothécaire", "Administrateur"],
                ),
            ],
        ],
        "Créer le compte",
        save,
    )


def my_info_form(app, on_done=None):
    user = app.user

    def top(parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 18))
        avatar(row, user.full, 64, palette=0 if user.is_admin else 1).pack(side="left")
        button(
            row,
            "Changer la photo",
            "sec",
            "M",
            command=lambda: app.toast(
                "Sélecteur de photo à brancher (filedialog + CTkImage)."
            ),
        ).pack(side="left", padx=16)

    def save(v):
        user.first, user.last, user.email = v["first"], v["last"], v["email"]
        if v["password"]:
            user.password = v["password"]
        if on_done:
            on_done()

    FormDialog(
        app,
        "Mes informations",
        "Modifiez vos informations personnelles",
        [
            [
                dict(key="first", label="Prénom", value=user.first),
                dict(key="last", label="Nom", value=user.last),
            ],
            [dict(key="email", label="Adresse e-mail", value=user.email)],
            [
                dict(
                    key="password",
                    label="Nouveau mot de passe (facultatif)",
                    kind="password",
                    optional=True,
                )
            ],
        ],
        "Enregistrer",
        save,
        top=top,
    )


# ══ Confirmation / information ════════════════════════════════════════════════
class ConfirmDialog(Modal):
    def __init__(self, app, title, message, confirm_text, on_confirm, danger=True):
        super().__init__(app, title, width=440)
        ctk.CTkLabel(
            self.body,
            text=message,
            font=theme.font(14),
            text_color=TEXT2,
            wraplength=380,
            justify="left",
        ).pack(anchor="w")
        self.add_footer(
            [
                ("Annuler", "sec", self.close),
                (confirm_text, "danger" if danger else "prim", self._ok),
            ]
        )
        self._on_confirm = on_confirm
        self.show()

    def _ok(self):
        self.close()
        self._on_confirm()


class InfoDialog(Modal):
    def __init__(self, app, title, message):
        super().__init__(app, title, width=440)
        ctk.CTkLabel(
            self.body,
            text=message,
            font=theme.font(14),
            text_color=TEXT2,
            wraplength=380,
            justify="left",
        ).pack(anchor="w")
        self.add_footer([("OK", "prim", self.close)])
        self.show()


# ══ Nouvel emprunt ════════════════════════════════════════════════════════════
class NewLoanDialog(Modal):
    def __init__(self, app, on_done):
        super().__init__(
            app, "Nouvel emprunt", "Chaque livre ajouté crée un emprunt distinct", 940
        )
        self.on_done = on_done
        self.added = []
        self.readers = {r.full: r for r in self.store.readers}
        names = list(self.readers) or ["—"]

        cols = ctk.CTkFrame(self.body, fg_color="transparent")
        cols.pack(fill="both", expand=True)
        cols.grid_columnconfigure(0, minsize=300)
        cols.grid_columnconfigure(1, weight=1)
        left = ctk.CTkFrame(cols, fg_color="transparent", width=300)
        left.grid(row=0, column=0, sticky="n")
        right = ctk.CTkFrame(cols, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(28, 0))

        # 1 – Lecteur
        self._step(left, 1, "Lecteur")
        self.reader_field = Field(left, None, "list", options=names)
        self.reader_field.pack(fill="x", pady=(10, 8))
        self.reader_field.on_change(self._reader_changed)
        self.reader_card = ctk.CTkFrame(
            left, fg_color=BG, border_width=1, border_color=BORDER, corner_radius=14
        )
        self.reader_card.pack(fill="x")
        self._reader_changed()

        # 3 – Date limite
        self._step(left, 3, "Date limite").pack_configure(pady=(24, 0))
        self.date_field = Field(
            left,
            None,
            "text",
            value=fmt(TODAY.replace() and TODAY.fromordinal(TODAY.toordinal() + 14)),
        )
        self.date_field.pack(fill="x", pady=(10, 8))
        ctk.CTkLabel(
            left,
            text="Par défaut : 2 semaines à partir d’aujourd’hui. La date peut être "
            "modifiée et s’applique à tous les livres.",
            font=theme.font(12),
            text_color=TEXT2,
            wraplength=290,
            justify="left",
        ).pack(anchor="w")

        # 2 – Livres
        self._step(right, 2, "Livres")
        self.search = Field(
            right, None, "search", placeholder="Rechercher un titre ou un auteur…"
        )
        self.search.pack(fill="x", pady=(10, 8))
        self.search.on_change(self._render_results)
        self.results = ctk.CTkScrollableFrame(
            right, fg_color="transparent", height=150, corner_radius=0
        )
        self.results.pack(fill="x")
        head = ctk.CTkFrame(right, fg_color="transparent")
        head.pack(fill="x", pady=(10, 6))
        label(head, "Livres ajoutés", 13, TEXT, "bold").pack(side="left")
        self.count_host = ctk.CTkFrame(head, fg_color="transparent")
        self.count_host.pack(side="left", padx=8)
        self.added_host = ctk.CTkScrollableFrame(
            right, fg_color="transparent", height=130, corner_radius=0
        )
        self.added_host.pack(fill="x")

        self.error = label(self.body, "", 12, RED)
        self.error.pack(anchor="w", pady=(8, 0))
        _cancel, self.ok_btn = self.add_footer(
            [("Annuler", "sec", self.close), ("Créer 0 emprunt", "prim", self.submit)]
        )
        self.ok_btn.configure(width=181)
        self._render_results()
        self._render_added()
        self.show()

    def _step(self, parent, n, text):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(anchor="w")
        c = ctk.CTkFrame(f, width=22, height=22, corner_radius=11, fg_color=GREEN_LIGHT)
        c.pack_propagate(False)
        c.pack(side="left")
        ctk.CTkLabel(
            c, text=str(n), font=theme.font(12, "bold"), text_color=theme.GREEN_DARK
        ).place(relx=0.5, rely=0.5, anchor="center")
        label(f, text, 14, TEXT, "bold").pack(side="left", padx=8)
        return f

    def _reader_changed(self):
        for w in self.reader_card.winfo_children():
            w.destroy()
        reader = self.readers.get(self.reader_field.get())
        if not reader:
            return
        avatar(self.reader_card, reader.full, 44).pack(side="left", padx=14, pady=14)
        texts = ctk.CTkFrame(self.reader_card, fg_color="transparent")
        texts.pack(side="left")
        label(texts, reader.full, 13, TEXT, "bold").pack(anchor="w")
        label(texts, trunc(reader.email, 28), 12, TEXT2).pack(anchor="w")

    def _book_row(
        self, parent, book, action_text, action_kind, command, icon_only=False
    ):
        row = ctk.CTkFrame(
            parent,
            fg_color=SURFACE,
            border_width=1,
            border_color=BORDER,
            corner_radius=12,
        )
        row.pack(fill="x", pady=(0, 6))
        cover(row, 30, 42).pack(side="left", padx=12, pady=9)
        texts = ctk.CTkFrame(row, fg_color="transparent")
        texts.pack(side="left")
        label(texts, trunc(book.title, 30), 13, TEXT, "bold").pack(anchor="w")
        label(texts, book.author, 12, TEXT2).pack(anchor="w")
        b = button(
            row,
            action_text,
            action_kind,
            "S",
            command=command,
            width=32 if icon_only else None,
        )
        b.pack(side="right", padx=12)

    def _render_results(self):
        for w in self.results.winfo_children():
            w.destroy()
        q = self.search.get().lower()
        added_ids = {b.id for b in self.added}
        matches = [
            b
            for b in self.store.books
            if self.store.book_available(b.id)
            and b.id not in added_ids
            and (q in b.title.lower() or q in b.author.lower())
        ][:20]
        if not matches:
            label(self.results, "Aucun livre disponible.", 12, TEXT2).pack(
                anchor="w", pady=8
            )
        for b in matches:
            self._book_row(self.results, b, "Ajouter", "sec", lambda b=b: self._add(b))

    def _render_added(self):
        for w in self.added_host.winfo_children():
            w.destroy()
        for w in self.count_host.winfo_children():
            w.destroy()
        tag(self.count_host, str(len(self.added)), "emprunte").pack()
        for b in self.added:
            self._book_row(
                self.added_host,
                b,
                "✕",
                "sec",
                lambda b=b: self._remove(b),
                icon_only=True,
            )
        n = len(self.added)
        self.ok_btn.configure(text=f"Créer {n} emprunt{'s' if n > 1 else ''}")

    def _add(self, book):
        self.added.append(book)
        self._render_results()
        self._render_added()

    def _remove(self, book):
        self.added.remove(book)
        self._render_results()
        self._render_added()

    def submit(self):
        reader = self.readers.get(self.reader_field.get())
        due = parse_date(self.date_field.get())
        if not reader:
            self.error.configure(text="Choisissez un lecteur.")
        elif not self.added:
            self.error.configure(text="Ajoutez au moins un livre.")
        elif due is None or due < TODAY:
            self.error.configure(
                text="Date limite invalide (format JJ.MM.AAAA, pas dans le passé)."
            )
        else:
            for b in self.added:
                self.store.add_loan(b.id, reader.id, TODAY, due)
            self.close()
            self.on_done()


# ══ Retour d'un livre ═════════════════════════════════════════════════════════
class ReturnDialog(Modal):
    def __init__(self, app, loan, on_done):
        super().__init__(
            app, "Rendre un livre", "Indiquez l’état du livre au retour", 640
        )
        self.loan, self.on_done = loan, on_done
        self.book = self.store.book(loan.book_id)
        reader = self.store.reader(loan.reader_id)
        self.value = max(1, min(10, self.book.condition))

        box = ctk.CTkFrame(
            self.body,
            fg_color=BG,
            border_width=1,
            border_color=BORDER,
            corner_radius=14,
        )
        box.pack(fill="x")
        cover(box, 56, 80).pack(side="left", padx=16, pady=16)
        texts = ctk.CTkFrame(box, fg_color="transparent")
        texts.pack(side="left", pady=16)
        label(texts, self.book.title, 15, TEXT, "bold").pack(anchor="w")
        label(texts, self.book.author, 13, TEXT2).pack(anchor="w")
        label(texts, f"Emprunté par {reader.full}", 13, TEXT).pack(
            anchor="w", pady=(4, 0)
        )
        label(
            texts,
            f"Emprunté le {fmt(loan.borrowed)} · limite le {fmt(loan.due)}",
            12,
            TEXT2,
        ).pack(anchor="w")
        if loan.overdue:
            tag(box, f"{loan.days_late} j de retard", "retard").pack(
                side="right", padx=16
            )

        label(self.body, "État du livre (échelle de 1 à 10)", 13, TEXT, "bold").pack(
            anchor="w", pady=(18, 8)
        )
        scale = ctk.CTkFrame(self.body, fg_color="transparent")
        scale.pack(anchor="w")
        self.buttons = {}
        for i in range(1, 11):
            b = ctk.CTkButton(
                scale,
                text=str(i),
                width=48,
                height=48,
                corner_radius=12,
                font=theme.font(16, "bold"),
                border_width=1,
                command=lambda i=i: self.select(i),
            )
            b.pack(side="left", padx=(0, 8))
            self.buttons[i] = b

        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(anchor="w", pady=(12, 0))
        label(row, "Étiquette attribuée :", 13, TEXT2).pack(side="left")
        self.tag_host = ctk.CTkFrame(row, fg_color="transparent")
        self.tag_host.pack(side="left", padx=10)
        label(
            self.body,
            "1–3 Hors d’usage · 4–5 Abîmé · 6–7 Usé · 8–9 Bon état · 10 Neuf",
            12,
            TEXT2,
        ).pack(anchor="w", pady=(10, 0))

        self.warning = ctk.CTkFrame(self.body, fg_color=RED_LIGHT, corner_radius=12)
        ctk.CTkLabel(
            self.warning,
            text="!  À partir de 3/10, le livre est considéré comme hors d’usage. "
            "Après validation, il vous sera proposé de le retirer du catalogue.",
            font=theme.font(13),
            text_color=RED,
            wraplength=520,
            justify="left",
        ).pack(padx=14, pady=14)

        self.add_footer(
            [("Annuler", "sec", self.close), ("Valider le retour", "prim", self.submit)]
        )
        self.select(self.value, fit=False)
        self.show()

    def select(self, value, fit=True):
        self.value = value
        for i, b in self.buttons.items():
            if i == value:
                b.configure(
                    fg_color=GREEN,
                    text_color=WHITE,
                    border_color=GREEN,
                    hover_color=GREEN,
                )
            else:
                b.configure(
                    fg_color=SURFACE,
                    text_color=TEXT,
                    border_color=BORDER,
                    hover_color=ALT,
                )
        for w in self.tag_host.winfo_children():
            w.destroy()
        text, kind = condition_info(value)
        tag(self.tag_host, text, kind).pack()
        if value <= OUT_OF_SERVICE_MAX:
            self.warning.pack(fill="x", pady=(16, 0))
        else:
            self.warning.pack_forget()
        if fit:
            self.fit()

    def submit(self):
        self.store.return_loan(self.loan, self.value)
        book, value = self.book, self.value
        self.close()
        if value <= OUT_OF_SERVICE_MAX:
            OutOfServiceDialog(self.app, book, self.on_done)
        else:
            self.on_done()


class OutOfServiceDialog(Modal):
    def __init__(self, app, book, on_done):
        super().__init__(app, "Livre hors d’usage", width=440, header=False)
        self.book, self.on_done = book, on_done
        circle = ctk.CTkFrame(
            self.body, width=40, height=40, corner_radius=20, fg_color=RED_LIGHT
        )
        circle.pack_propagate(False)
        circle.pack(side="left", anchor="n")
        ctk.CTkLabel(
            circle, text="!", font=theme.font(18, "bold"), text_color=RED
        ).place(relx=0.5, rely=0.5, anchor="center")
        texts = ctk.CTkFrame(self.body, fg_color="transparent")
        texts.pack(side="left", padx=14)
        label(texts, "Livre hors d’usage", 15, TEXT, "bold").pack(anchor="w")
        ctk.CTkLabel(
            texts,
            text=f"« {book.title} » est noté {book.condition}/10. "
            "Souhaitez-vous le retirer du catalogue ?",
            font=theme.font(13),
            text_color=TEXT2,
            wraplength=300,
            justify="left",
        ).pack(anchor="w", pady=(4, 0))
        self.add_footer(
            [
                ("Plus tard", "soft", self.later),
                ("Retirer le livre", "danger", self.remove),
            ]
        )
        self.show()

    def later(self):
        self.close()
        self.on_done()

    def remove(self):
        self.store.delete_book(self.book)
        self.close()
        self.on_done()
