import customtkinter as ctk

from view.theme import TEXT
from view.ui import label, tag

STATES = ["Tous les états", "Neuf", "Bon état", "Usé", "Abîmé", "Hors d’usage"]


def _state_cell(parent, cond, text, kind):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    label(f, f"{cond}/10", 13, TEXT).pack(side="left", padx=(0, 8))
    tag(f, text, kind).pack(side="left")
    return f
