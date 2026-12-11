import customtkinter as ctk

from view.theme import BG


class Page(ctk.CTkScrollableFrame):
    def __init__(self, app, **kw):
        super().__init__(app.content, fg_color=BG, corner_radius=0)
        self.app, self.store = app, app.store
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=40, pady=(32, 40))
        self.build(**kw)

    def build(self, **kw):
        raise NotImplementedError
