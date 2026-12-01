
import customtkinter as ctk

from ui import theme


class SetupScreen(ctk.CTkFrame):

    def __init__(self, parent, auth, on_complete, on_back):

        super().__init__(
            parent,
            fg_color=theme.WHITE,
            corner_radius=0
        )

        self.auth = auth
        self.on_complete = on_complete
        self.on_back = on_back
        self.password_visible = False

        self.build_interface()

    def build_interface(self):

        card = ctk.CTkFrame(
            self,
            width=460,
            height=680,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=16
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text="CypherSafe",
            font=theme.heading_font(),
            text_color=theme.PRIMARY
        ).pack(pady=(30, 8))

        ctk.CTkLabel(
            card,
            text="Create your account",
            font=theme.subheading_font(),
            text_color=theme.DARK_GREEN
        ).pack()

        ctk.CTkLabel(
            card,
            text="Set up your secure password vault.",
            font=theme.label_font(),
            text_color=theme.MUTED_TEXT
        ).pack(pady=(5, 20))

        form = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        form.pack(fill="x", padx=40)

        self.username_entry = self.create_field(
            form,
            "Username",
            "Choose a username"
        )

        self.password_entry = self.create_field(
            form,
            "Master password",
            "Create a master password",
            secret=True
        )

        self.confirm_entry = self.create_field(
            form,
            "Confirm master password",
            "Confirm your master password",
            secret=True
        )

        ctk.CTkCheckBox(
            form,
            text="Show passwords",
            font=theme.small_font(),
            text_color=theme.DARK_GREEN,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            border_color=theme.LIGHT_GREY,
            command=self.toggle_passwords
        ).pack(anchor="w", pady=(0, 10))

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
            wraplength=370
        ).pack(anchor="w", pady=(4, 8))

        self.message = ctk.CTkLabel(
            form,
            text="",
            font=theme.small_font(),
            text_color=theme.ERROR,
            wraplength=370
        )

        self.message.pack(fill="x")

        theme.create_button(
            form,
            text="Create Account",
            command=self.register
        ).pack(fill="x", pady=(8, 10))

        ctk.CTkButton(
            form,
            text="Back to login",
            fg_color="transparent",
            hover_color=theme.LIGHT_GREEN,
            text_color=theme.PRIMARY,
            font=theme.label_font(),
            command=self.on_back
        ).pack(fill="x")

        self.confirm_entry.bind(
            "<Return>",
            lambda event: self.register()
        )

    def create_field(
        self,
        parent,
        label,
        placeholder,
        secret=False
    ):

        ctk.CTkLabel(
            parent,
            text=label,
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        entry = theme.create_entry(
            parent,
            placeholder=placeholder,
            show="*" if secret else ""
        )

        entry.pack(
            fill="x",
            pady=(4, 12)
        )

        return entry

    def toggle_passwords(self):

        self.password_visible = not self.password_visible

        show = "" if self.password_visible else "*"

        self.password_entry.configure(show=show)
        self.confirm_entry.configure(show=show)

    def register(self):

        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_entry.get()

        success, message = self.auth.register(
            username,
            password,
            confirm_password
        )

        if success:

            self.password_entry.delete(0, "end")
            self.confirm_entry.delete(0, "end")

            self.on_complete()

        else:

            self.message.configure(text=message)
