"""Composants réutilisables : équivalents CustomTkinter des composants Figma."""

import customtkinter as ctk

from view import theme
from view.theme import (
    ALT,
    AMBER,
    AMBER_LIGHT,
    BG,
    BORDER,
    GREEN,
    GREEN_DARK,
    GREEN_HOVER,
    GREEN_LIGHT,
    PLACEHOLDER,
    RED,
    RED_HOVER,
    RED_LIGHT,
    RED_LIGHT_HOVER,
    SURFACE,
    TEXT,
    TEXT2,
    WHITE,
)


# ── Texte ─────────────────────────────────────────────────────────────────────
def label(
    parent, text, size=14, color=TEXT, weight="normal", serif=False, anchor="w", **kw
):
    f = theme.serif(size, weight) if serif else theme.font(size, weight)
    return ctk.CTkLabel(
        parent, text=text, font=f, text_color=color, anchor=anchor, **kw
    )


def trunc(text, n):
    return text if len(text) <= n else text[: n - 1] + "…"


# ── Boutons (Bouton/prim|sec|soft|danger|dangerSoft, tailles M et S) ──────────
_BUTTON_STYLES = {
    "prim": dict(
        fg_color=GREEN, hover_color=GREEN_HOVER, text_color=WHITE, border_width=0
    ),
    "sec": dict(
        fg_color=SURFACE,
        hover_color=ALT,
        text_color=GREEN_DARK,
        border_width=1,
        border_color=BORDER,
    ),
    "soft": dict(
        fg_color="transparent",
        hover_color=GREEN_LIGHT,
        text_color=GREEN_DARK,
        border_width=0,
    ),
    "danger": dict(
        fg_color=RED, hover_color=RED_HOVER, text_color=WHITE, border_width=0
    ),
    "dangersoft": dict(
        fg_color=RED_LIGHT, hover_color=RED_LIGHT_HOVER, text_color=RED, border_width=0
    ),
}


def button(parent, text="", kind="sec", size="M", icon=None, command=None, width=None):
    height, radius, fsize, pad = (40, 10, 14, 18) if size == "M" else (32, 8, 13, 12)
    caption = f"{icon}  {text}" if icon and text else (icon or text)
    f = theme.font(fsize, "bold")
    return ctk.CTkButton(
        parent,
        text=caption,
        height=height,
        corner_radius=radius,
        font=f,
        command=command,
        width=width or f.measure(caption) + 2 * pad + 6,
        **_BUTTON_STYLES[kind],
    )


def icon_button(parent, glyph, kind="sec", command=None):
    """BoutonIcone/* : 32×32."""
    return ctk.CTkButton(
        parent,
        text=glyph,
        width=32,
        height=32,
        corner_radius=8,
        font=theme.font(14, "bold"),
        command=command,
        **_BUTTON_STYLES[kind],
    )


# ── Tags (Tag/*) ──────────────────────────────────────────────────────────────
_TAGS = {
    "retard": (RED_LIGHT, RED),
    "neuf": (GREEN, WHITE),
    "hs": (RED, WHITE),
    "emprunte": (GREEN_LIGHT, GREEN_DARK),
    "commande": (AMBER_LIGHT, AMBER),
    "bon": (GREEN_LIGHT, GREEN_DARK),
    "dispo": (GREEN_LIGHT, GREEN_DARK),
    "use": (AMBER_LIGHT, AMBER),
    "abime": (RED_LIGHT, RED),
    "neutre": (ALT, TEXT2),
}


def tag(parent, text, kind="neutre"):
    bg, fg = _TAGS[kind]
    f = theme.font(12)
    return ctk.CTkLabel(
        parent,
        text=text,
        font=f,
        text_color=fg,
        fg_color=bg,
        corner_radius=12,
        height=24,
        width=f.measure(text) + 24,
    )


# ── Avatars / couvertures ─────────────────────────────────────────────────────
AVATAR_PALETTES = [
    (GREEN_LIGHT, GREEN_DARK),
    (AMBER_LIGHT, AMBER),
    (RED_LIGHT, RED),
    (ALT, TEXT2),
]


def initials(name):
    parts = name.split()
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


def avatar(parent, name, size=28, palette=None):
    bg, fg = AVATAR_PALETTES[
        palette if palette is not None else sum(map(ord, name)) % 4
    ]
    frame = ctk.CTkFrame(
        parent, width=size, height=size, corner_radius=size // 2, fg_color=bg
    )
    frame.pack_propagate(False)
    ctk.CTkLabel(
        frame,
        text=initials(name),
        font=theme.font(max(10, int(size * 0.38)), "bold"),
        text_color=fg,
    ).place(relx=0.5, rely=0.5, anchor="center")
    return frame


def cover(parent, w=28, h=40, radius=6):
    return ctk.CTkFrame(
        parent, width=w, height=h, corner_radius=radius, fg_color=PLACEHOLDER
    )


# ── Champs (Champ/texte|mdp|recherche|liste|date) ─────────────────────────────
class Field(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        label_text=None,
        kind="text",
        value="",
        placeholder="",
        options=None,
        width=None,
    ):
        super().__init__(parent, fg_color="transparent")
        self.kind = kind
        self._cb = None
        if label_text:
            label(self, label_text, 12, TEXT2).pack(anchor="w", pady=(0, 6))
        box = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            border_color=BORDER,
            border_width=1,
            corner_radius=10,
            height=44,
        )
        box.pack_propagate(False)
        if width:
            box.configure(width=width)
            box.pack(anchor="w")
        else:
            box.pack(fill="x")

        if kind == "list":
            options = options or [""]
            self.var = ctk.StringVar(value=value if value in options else options[0])
            self.widget = ctk.CTkOptionMenu(
                box,
                values=options,
                variable=self.var,
                anchor="w",
                font=theme.font(14),
                dropdown_font=theme.font(14),
                fg_color=WHITE,
                button_color=WHITE,
                button_hover_color=ALT,
                text_color=TEXT,
                dropdown_fg_color=SURFACE,
                dropdown_text_color=TEXT,
                dropdown_hover_color=GREEN_LIGHT,
                corner_radius=8,
                command=lambda _v: self._fire(),
            )
            self.widget.pack(fill="both", expand=True, padx=2, pady=2)
        else:
            self.widget = ctk.CTkEntry(
                box,
                placeholder_text=placeholder,
                show="•" if kind == "password" else "",
                border_width=0,
                fg_color=WHITE,
                text_color=TEXT,
                font=theme.font(14),
                placeholder_text_color=TEXT2,
            )
            self.widget.pack(fill="both", expand=True, padx=10, pady=2)
            if value:
                self.widget.insert(0, value)
            self.widget.bind("<KeyRelease>", lambda _e: self._fire())

    def _fire(self):
        if self._cb:
            self._cb()

    def on_change(self, cb):
        self._cb = cb

    def get(self):
        return self.var.get() if self.kind == "list" else self.widget.get().strip()

    def focus(self):
        if self.kind != "list":
            self.widget.focus_set()


# ── Tableau (En-tête + lignes, colonnes proportionnelles) ─────────────────────
class Table(ctk.CTkFrame):
    """columns = [(titre, poids, largeur_min), …]"""

    def __init__(self, parent, columns):
        super().__init__(
            parent,
            fg_color=SURFACE,
            border_color=BORDER,
            border_width=1,
            corner_radius=14,
        )
        self.columns = columns
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=1, pady=(1, 0))
        self._configure_columns(header)
        for i, (title, _w, _m) in enumerate(columns):
            label(header, title, 12, TEXT2, "bold").grid(
                row=0, column=i, sticky="w", padx=self._pad(i), pady=12
            )

    @staticmethod
    def _pad(i):
        return (20, 8) if i == 0 else (8, 8)

    def _configure_columns(self, frame):
        for i, (_t, weight, minsize) in enumerate(self.columns):
            frame.grid_columnconfigure(i, weight=weight, minsize=minsize)

    def add_row(self, *cells):
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x")
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=1)
        self._configure_columns(row)
        for i, cell in enumerate(cells):
            widget = cell(row) if callable(cell) else label(row, str(cell), 13, TEXT)
            widget.grid(row=0, column=i, sticky="w", padx=self._pad(i), pady=9)

    def add_message(self, text):
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x")
        label(self, text, 13, TEXT2).pack(padx=20, pady=20, anchor="w")


# ── Cellules de tableau ───────────────────────────────────────────────────────
def book_cell(parent, book):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    cover(f).pack(side="left")
    texts = ctk.CTkFrame(f, fg_color="transparent")
    texts.pack(side="left", padx=(12, 0))
    label(texts, trunc(book.title, 34), 13, TEXT, "bold").pack(anchor="w")
    label(texts, book.author, 12, TEXT2).pack(anchor="w")
    return f


def reader_cell(parent, reader_name):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    avatar(f, reader_name, 28).pack(side="left")
    label(f, reader_name, 13, TEXT).pack(side="left", padx=(10, 0))
    return f


def actions_cell(parent, *buttons):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    for make in buttons:
        make(f).pack(side="left", padx=(0, 8))
    return f


# ── Cartes de livre (Carte/Retard|Emprunt|Commande) ───────────────────────────
def loan_card(parent, title, author, line1, line2, tag_text, tag_kind):
    card = ctk.CTkFrame(
        parent,
        width=340,
        height=148,
        corner_radius=14,
        fg_color=SURFACE,
        border_width=1,
        border_color=BORDER,
    )
    card.pack_propagate(False)
    cover(card, 72, 116).pack(side="left", padx=16, pady=16, anchor="n")
    info = ctk.CTkFrame(card, fg_color="transparent")
    info.pack(side="left", fill="both", expand=True, padx=(0, 16), pady=16)
    tag(info, tag_text, tag_kind).pack(side="bottom", anchor="w", pady=(6, 0))
    label(info, trunc(line2, 30), 12, TEXT2).pack(side="bottom", anchor="w")
    label(info, trunc(line1, 28), 13, TEXT, "bold").pack(side="bottom", anchor="w")
    label(info, trunc(title, 24), 15, TEXT, "bold").pack(side="top", anchor="w")
    label(info, trunc(author, 28), 13, TEXT2).pack(side="top", anchor="w")
    return card


# ── En-têtes de page ──────────────────────────────────────────────────────────
def page_header(parent, title, subtitle, actions=(), back=None):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.pack(fill="x")
    left = ctk.CTkFrame(frame, fg_color="transparent")
    left.pack(side="left")
    if back:
        button(left, back[0], "soft", "S", icon="←", command=back[1]).pack(
            anchor="w", pady=(0, 4)
        )
    label(left, title, 30, serif=True).pack(anchor="w")
    label(left, subtitle, 13, TEXT2).pack(anchor="w")
    right = ctk.CTkFrame(frame, fg_color="transparent")
    right.pack(side="right")
    for make in actions:
        make(right).pack(side="left", padx=(12, 0))
    return frame


def section_title(parent, text, count=None, count_kind="neutre"):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    label(f, text, 20, serif=True).pack(side="left")
    if count is not None:
        tag(f, str(count), count_kind).pack(side="left", padx=(10, 0))
    return f


def clickable(widget, command):
    """Rend un conteneur (et tous ses enfants) cliquable."""

    def walk(w):
        if isinstance(w, ctk.CTkButton):
            return

        def handle_click(_event):
            command()
            return "break"

        w.bind("<Button-1>", handle_click, add="+")
        try:
            w.configure(cursor="hand2")
        except Exception:
            pass
        for child in w.winfo_children():
            walk(child)

    walk(widget)
