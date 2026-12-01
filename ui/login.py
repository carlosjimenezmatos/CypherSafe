
import customtkinter as ctk

from ui import theme


class LoginScreen(ctk.CTkFrame):

    def __init__(
        self,
        parent,
        auth,
        on_login,
        on_register
    ):

        super().__init__(
            parent,
            fg_color=theme.WHITE,
            corner_radius=0
        )

        self.auth = auth
        self.on_login = on_login
        self.on_register = on_register

        self.build_interface()

    def build_interface(self):

        self.background = theme.create_background(self)

        self.card = ctk.CTkFrame(
            self,
            width=440,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=18
        )

        self.card.place(
            relx=0.5,
            rely=0.46,
            anchor="center"
        )

        theme.create_logo(
            self.card,
            size=72
        ).pack(pady=(28, 10))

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
        ).pack(pady=(3, 24))

        form = ctk.CTkFrame(
            self.card,
            fg_color="transparent",
            width=350
        )

        form.pack(
            fill="x",
            padx=42,
            pady=(0, 24)
        )

        ctk.CTkLabel(
            form,
            text="Username",
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        self.username_entry = theme.create_entry(
            form,
            placeholder="Enter your username",
            width=350
        )

        self.username_entry.pack(
            fill="x",
            pady=(5, 16)
        )

        ctk.CTkLabel(
            form,
            text="Master password",
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        self.password_field = theme.PasswordField(
            form,
            placeholder="Enter your master password"
        )

        self.password_field.pack(
            fill="x",
            pady=(5, 8)
        )

        self.message = ctk.CTkLabel(
            form,
            text="",
            font=theme.small_font(),
            text_color=theme.ERROR,
            wraplength=340
        )

        self.message.pack(fill="x")

        theme.create_button(
            form,
            text="Login",
            command=self.login
        ).pack(
            fill="x",
            pady=(8, 10)
        )

        theme.create_link(
            form,
            text="Create an account",
            command=self.on_register
        ).pack(fill="x")

        self.password_field.entry.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username_entry.bind(
            "<Return>",
            lambda event:
                self.password_field.focus_entry()
        )

        self.username_entry.focus_set()

    def login(self):

        username = self.username_entry.get()
        password = self.password_field.get()

        success, message = self.auth.login(
            username,
            password
        )

        self.password_field.clear()

        if success:

            self.on_login()

        else:

            self.message.configure(text=message)
            self.password_field.focus_entry()
