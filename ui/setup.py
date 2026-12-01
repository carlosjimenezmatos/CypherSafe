
import customtkinter as ctk

from ui import theme


class SetupScreen(ctk.CTkFrame):

    def __init__(
        self,
        parent,
        auth,
        on_complete,
        on_back
    ):

        super().__init__(
            parent,
            fg_color=theme.WHITE,
            corner_radius=0
        )

        self.auth = auth
        self.on_complete = on_complete
        self.on_back = on_back

        self.build_interface()

    def build_interface(self):

        self.background = theme.create_background(self)

        card = ctk.CTkFrame(
            self,
            width=480,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=18
        )

        card.place(
            relx=0.5,
            rely=0.47,
            anchor="center"
        )

        theme.create_logo(
            card,
            size=48
        ).pack(pady=(18, 5))

        ctk.CTkLabel(
            card,
            text="CypherSafe",
            font=theme.heading_font(),
            text_color=theme.PRIMARY
        ).pack()

        ctk.CTkLabel(
            card,
            text="Create your account",
            font=theme.subheading_font(),
            text_color=theme.DARK_GREEN
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            card,
            text="Set up your secure password vault.",
            font=theme.label_font(),
            text_color=theme.MUTED_TEXT
        ).pack(pady=(3, 14))

        form = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        form.pack(
            fill="x",
            padx=40,
            pady=(0, 15)
        )

        self.create_label(form, "Username")

        self.username_entry = theme.create_entry(
            form,
            placeholder="Choose a username",
            width=380
        )

        self.username_entry.pack(
            fill="x",
            pady=(4, 10)
        )

        self.create_label(form, "Master password")

        self.password_field = theme.PasswordField(
            form,
            placeholder="Create a master password"
        )

        self.password_field.pack(
            fill="x",
            pady=(4, 10)
        )

        self.create_label(
            form,
            "Confirm master password"
        )

        self.confirm_field = theme.PasswordField(
            form,
            placeholder="Confirm your master password"
        )

        self.confirm_field.pack(
            fill="x",
            pady=(4, 10)
        )

        ctk.CTkLabel(
            form,
            text="Use at least 12 characters.",
            font=theme.small_font(),
            text_color=theme.MUTED_TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            form,
            text="Keep your master password safe. "
                 "It cannot be recovered.",
            font=theme.small_font(),
            text_color=theme.MUTED_TEXT,
            wraplength=380,
            justify="left"
        ).pack(
            anchor="w",
            pady=(2, 4)
        )

        self.message = ctk.CTkLabel(
            form,
            text="",
            font=theme.small_font(),
            text_color=theme.ERROR,
            wraplength=380
        )

        self.message.pack(fill="x")

        theme.create_button(
            form,
            text="Create Account",
            command=self.register
        ).pack(
            fill="x",
            pady=(5, 5)
        )

        theme.create_link(
            form,
            text="Back to login",
            command=self.on_back
        ).pack(fill="x")

        self.confirm_field.entry.bind(
            "<Return>",
            lambda event: self.register()
        )

        self.username_entry.focus_set()

    def create_label(self, parent, text):

        ctk.CTkLabel(
            parent,
            text=text,
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

    def register(self):

        username = self.username_entry.get()
        password = self.password_field.get()
        confirm_password = self.confirm_field.get()

        success, message = self.auth.register(
            username,
            password,
            confirm_password
        )

        if success:

            self.password_field.clear()
            self.confirm_field.clear()

            self.on_complete()

        else:

            self.message.configure(text=message)
