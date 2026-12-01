
import tkinter as tk
import customtkinter as ctk

from ui import theme


class LoginScreen(ctk.CTkFrame):

    def __init__(self, parent, auth, on_login, on_register):

        super().__init__(
            parent,
            fg_color=theme.WHITE,
            corner_radius=0
        )

        self.auth = auth
        self.on_login = on_login
        self.on_register = on_register
        self.password_visible = False

        self.build_interface()

    def build_interface(self):

        self.background = tk.Canvas(
            self,
            bg=theme.WHITE,
            highlightthickness=0
        )

        self.background.place(
            relwidth=1,
            relheight=1
        )

        self.background.bind(
            "<Configure>",
            self.draw_background
        )

        self.card = ctk.CTkFrame(
            self,
            width=420,
            height=540,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=16
        )

        self.card.place(
            relx=0.5,
            rely=0.46,
            anchor="center"
        )

        self.card.pack_propagate(False)

        # Padlock logo
        logo = tk.Canvas(
            self.card,
            width=80,
            height=80,
            bg=theme.WHITE,
            highlightthickness=0
        )

        logo.pack(pady=(25, 5))

        logo.create_arc(
            22, 5, 58, 55,
            start=0,
            extent=180,
            style="arc",
            outline=theme.PRIMARY,
            width=7
        )

        logo.create_rectangle(
            14, 30, 66, 72,
            fill=theme.PRIMARY,
            outline=theme.PRIMARY
        )

        logo.create_oval(
            35, 42, 45, 52,
            fill=theme.WHITE,
            outline=theme.WHITE
        )

        logo.create_rectangle(
            38, 48, 42, 61,
            fill=theme.WHITE,
            outline=theme.WHITE
        )

        ctk.CTkLabel(
            self.card,
            text="CypherSafe",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack()

        ctk.CTkLabel(
            self.card,
            text="Secure your digital life",
            font=theme.description_font(),
            text_color=theme.MUTED_TEXT
        ).pack(pady=(2, 20))

        form = ctk.CTkFrame(
            self.card,
            fg_color="transparent"
        )

        form.pack(
            fill="x",
            padx=40
        )

        ctk.CTkLabel(
            form,
            text="Username",
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        self.username_entry = theme.create_entry(
            form,
            placeholder="Enter your username"
        )

        self.username_entry.pack(
            fill="x",
            pady=(4, 14)
        )

        ctk.CTkLabel(
            form,
            text="Master password",
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        password_frame = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        password_frame.pack(
            fill="x",
            pady=(4, 10)
        )

        self.password_entry = theme.create_entry(
            password_frame,
            placeholder="Enter your master password",
            show="*"
        )

        self.password_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.toggle_button = ctk.CTkButton(
            password_frame,
            text="Show",
            width=55,
            height=44,
            fg_color=theme.LIGHT_GREEN,
            hover_color=theme.LIGHT_GREY,
            text_color=theme.PRIMARY,
            font=theme.small_font(),
            command=self.toggle_password
        )

        self.toggle_button.pack(
            side="right",
            padx=(5, 0)
        )

        self.message = ctk.CTkLabel(
            form,
            text="",
            font=theme.small_font(),
            text_color=theme.ERROR,
            wraplength=330
        )

        self.message.pack(fill="x")

        theme.create_button(
            form,
            text="Login",
            command=self.login
        ).pack(fill="x", pady=(8, 12))

        ctk.CTkButton(
            form,
            text="Create an account",
            fg_color="transparent",
            hover_color=theme.LIGHT_GREEN,
            text_color=theme.PRIMARY,
            font=theme.label_font(),
            command=self.on_register
        ).pack(fill="x")

        self.password_entry.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username_entry.focus_set()

    def draw_background(self, event):

        self.background.delete("all")

        width = event.width
        height = event.height

        self.background.create_polygon(
            0, height * 0.80,
            width * 0.20, height * 0.69,
            width * 0.48, height * 0.91,
            width * 0.75, height * 0.78,
            width, height * 0.72,
            width, height,
            0, height,
            fill="#E0EFE8",
            outline="",
            smooth=True
        )

        self.background.create_polygon(
            0, height * 0.90,
            width * 0.25, height * 0.79,
            width * 0.50, height * 0.98,
            width * 0.80, height * 0.88,
            width, height * 0.81,
            width, height,
            0, height,
            fill=theme.PRIMARY,
            outline="",
            smooth=True
        )

    def toggle_password(self):

        self.password_visible = not self.password_visible

        self.password_entry.configure(
            show="" if self.password_visible else "*"
        )

        self.toggle_button.configure(
            text="Hide" if self.password_visible else "Show"
        )

    def login(self):

        username = self.username_entry.get()
        password = self.password_entry.get()

        success, message = self.auth.login(
            username,
            password
        )

        if success:

            self.password_entry.delete(0, "end")
            self.on_login()

        else:

            self.message.configure(text=message)
            self.password_entry.delete(0, "end")
            self.password_entry.focus_set()
