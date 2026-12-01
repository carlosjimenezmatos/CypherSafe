
import customtkinter as ctk

from tkinter import messagebox
from cryptography.fernet import InvalidToken

from ui import theme
from ui.account_dialog import AccountDialog
from categories import get_categories
from vault import VaultManager


class DashboardScreen(ctk.CTkFrame):

    def __init__(self, parent, auth, on_logout):

        super().__init__(
            parent,
            fg_color=theme.WHITE,
            corner_radius=0
        )

        self.auth = auth
        self.vault = VaultManager(auth)
        self.on_logout = on_logout

        self.build_interface()
        self.refresh()

    def build_interface(self):

        # Sidebar
        sidebar = ctk.CTkFrame(
            self,
            width=210,
            fg_color=theme.PRIMARY,
            corner_radius=0
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="CypherSafe",
            font=theme.subheading_font(),
            text_color=theme.WHITE
        ).pack(pady=(30, 2))

        ctk.CTkLabel(
            sidebar,
            text="Password Manager",
            font=theme.small_font(),
            text_color=theme.WHITE
        ).pack(pady=(0, 35))

        self.nav_button(
            sidebar, "Home", self.show_home
        )

        self.nav_button(
            sidebar, "Add Password", self.add_password
        )

        self.nav_button(
            sidebar, "Categories", self.show_categories
        )

        self.nav_button(
            sidebar, "Settings", self.show_settings
        )

        ctk.CTkButton(
            sidebar,
            text="Log Out",
            fg_color=theme.DARK_GREEN,
            hover_color=theme.PRIMARY_HOVER,
            font=theme.button_font(),
            height=44,
            command=self.logout
        ).pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )

        # Main content
        content = ctk.CTkFrame(
            self,
            fg_color=theme.WHITE
        )

        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        user = self.auth.get_current_user()

        ctk.CTkLabel(
            content,
            text="Dashboard",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        ctk.CTkLabel(
            content,
            text=f"Welcome, {user['username']}. "
                 "Manage your saved passwords securely.",
            font=theme.label_font(),
            text_color=theme.MUTED_TEXT
        ).pack(anchor="w", pady=(0, 20))

        # Statistics
        stats = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        stats.pack(fill="x", pady=(0, 20))

        for column in range(3):
            stats.grid_columnconfigure(column, weight=1)

        self.total_label = self.stat_card(
            stats, 0, "Total Passwords", "0"
        )

        self.category_count = self.stat_card(
            stats, 1, "Categories", "0"
        )

        self.stat_card(
            stats, 2, "Vault Status", "Unlocked"
        )

        # Search and filters
        toolbar = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        toolbar.pack(fill="x", pady=(0, 15))

        self.search = theme.create_entry(
            toolbar,
            placeholder="Search passwords..."
        )

        self.search.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        self.search.bind(
            "<KeyRelease>",
            lambda event: self.refresh()
        )

        self.category_filter = ctk.CTkOptionMenu(
            toolbar,
            values=["All"] + get_categories(),
            fg_color=theme.PRIMARY,
            button_color=theme.PRIMARY_HOVER,
            button_hover_color=theme.DARK_GREEN,
            height=44,
            width=145,
            command=lambda value: self.refresh()
        )

        self.category_filter.pack(
            side="left",
            padx=(0, 8)
        )

        self.category_filter.set("All")

        theme.create_button(
            toolbar,
            text="+ Add Password",
            command=self.add_password,
            width=150
        ).pack(side="right")

        # Password table
        self.table = ctk.CTkScrollableFrame(
            content,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=8
        )

        self.table.pack(
            fill="both",
            expand=True
        )

        for column, weight in enumerate(
            [2, 2, 1, 2, 3]
        ):
            self.table.grid_columnconfigure(
                column,
                weight=weight
            )

    def nav_button(self, parent, text, command):

        ctk.CTkButton(
            parent,
            text=text,
            command=command,
            fg_color="transparent",
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            font=theme.label_font(),
            anchor="w",
            height=45
        ).pack(
            fill="x",
            padx=12,
            pady=3
        )

    def stat_card(self, parent, column, title, value):

        card = ctk.CTkFrame(
            parent,
            fg_color=theme.LIGHT_GREEN,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=10
        )

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w", padx=15, pady=(15, 5))

        label = ctk.CTkLabel(
            card,
            text=value,
            font=theme.heading_font(),
            text_color=theme.PRIMARY
        )

        label.pack(
            anchor="w",
            padx=15,
            pady=(0, 15)
        )

        return label

    def refresh(self):

        stats = self.vault.get_statistics()

        self.total_label.configure(
            text=str(stats["total_passwords"])
        )

        self.category_count.configure(
            text=str(stats["total_categories"])
        )

        entries = self.vault.get_passwords(
            search=self.search.get(),
            category=self.category_filter.get()
        )

        for widget in self.table.winfo_children():
            widget.destroy()

        headers = [
            "Website",
            "Username",
            "Password",
            "Category",
            "Actions"
        ]

        for column, header in enumerate(headers):

            ctk.CTkLabel(
                self.table,
                text=header,
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                    weight="bold"
                ),
                fg_color=theme.LIGHT_GREY,
                text_color=theme.DARK_GREEN,
                height=40
            ).grid(
                row=0,
                column=column,
                sticky="ew"
            )

        if not entries:

            ctk.CTkLabel(
                self.table,
                text="No passwords found.",
                font=theme.description_font(),
                text_color=theme.MUTED_TEXT
            ).grid(
                row=1,
                column=0,
                columnspan=5,
                pady=40
            )

            return

        for row, entry in enumerate(entries, start=1):

            self.create_row(row, entry)

    def create_row(self, row, entry):

        values = [
            entry["website"],
            entry["username"],
            "********",
            entry["category"]
        ]

        background = (
            theme.WHITE if row % 2
            else theme.LIGHT_GREEN
        )

        password_label = None

        for column, value in enumerate(values):

            label = ctk.CTkLabel(
                self.table,
                text=value,
                font=theme.small_font(),
                text_color=theme.DARK_GREEN,
                fg_color=background,
                height=50,
                wraplength=125
            )

            label.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=1,
                pady=1
            )

            if column == 2:
                password_label = label

        actions = ctk.CTkFrame(
            self.table,
            fg_color=background,
            corner_radius=0
        )

        actions.grid(
            row=row,
            column=4,
            sticky="nsew",
            pady=1
        )

        show_button = ctk.CTkButton(
            actions,
            text="Show",
            width=48,
            height=30,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            font=theme.small_font()
        )

        show_button.configure(
            command=lambda: self.toggle_password(
                entry,
                password_label,
                show_button
            )
        )

        show_button.pack(
            side="left",
            padx=3,
            pady=10
        )

        ctk.CTkButton(
            actions,
            text="Edit",
            width=45,
            height=30,
            fg_color=theme.LIGHT_GREY,
            hover_color=theme.LIGHT_GREEN,
            text_color=theme.DARK_GREEN,
            font=theme.small_font(),
            command=lambda: self.edit_password(entry)
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            actions,
            text="Delete",
            width=50,
            height=30,
            fg_color=theme.ERROR,
            hover_color=theme.ERROR_HOVER,
            font=theme.small_font(),
            command=lambda: self.delete_password(entry)
        ).pack(side="left", padx=3)

    def add_password(self):

        AccountDialog(
            self,
            self.vault,
            self.refresh
        )

    def edit_password(self, entry):

        AccountDialog(
            self,
            self.vault,
            self.refresh,
            entry=entry
        )

    def delete_password(self, entry):

        confirmed = messagebox.askyesno(
            "Delete Password",
            f"Delete the password for "
            f"{entry['website']}?",
            parent=self.winfo_toplevel()
        )

        if confirmed:

            self.vault.delete_password(entry["id"])
            self.refresh()

    def toggle_password(self, entry, label, button):

        if button.cget("text") == "Hide":

            label.configure(text="********")
            button.configure(text="Show")
            return

        dialog = ctk.CTkToplevel(self)

        dialog.title("Confirm Master Password")
        dialog.geometry("380x240")
        dialog.resizable(False, False)
        dialog.configure(fg_color=theme.WHITE)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Confirm Master Password",
            font=theme.subheading_font(),
            text_color=theme.DARK_GREEN
        ).pack(pady=(25, 10))

        password = theme.create_entry(
            dialog,
            placeholder="Enter master password",
            show="*"
        )

        password.pack(fill="x", padx=30, pady=10)

        error_label = ctk.CTkLabel(
            dialog,
            text="",
            text_color=theme.ERROR,
            font=theme.small_font()
        )

        error_label.pack()

        def confirm():

            try:

                revealed = self.vault.reveal_password(
                    entry["id"],
                    password.get()
                )

                label.configure(text=revealed)
                button.configure(text="Hide")

                password.delete(0, "end")
                dialog.destroy()

            except (PermissionError, ValueError) as error:

                error_label.configure(text=str(error))
                password.delete(0, "end")

            except InvalidToken:

                error_label.configure(
                    text="Unable to decrypt this password."
                )

        theme.create_button(
            dialog,
            text="Confirm",
            command=confirm
        ).pack(fill="x", padx=30, pady=10)

        password.bind(
            "<Return>",
            lambda event: confirm()
        )

        password.focus_set()

    def show_home(self):

        self.search.delete(0, "end")
        self.category_filter.set("All")
        self.refresh()

    def show_categories(self):

        dialog = ctk.CTkToplevel(self)

        dialog.title("Categories")
        dialog.geometry("350x550")
        dialog.configure(fg_color=theme.WHITE)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Categories",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack(pady=15)

        container = ctk.CTkScrollableFrame(
            dialog,
            fg_color=theme.WHITE
        )

        container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        def select_category(category):

            self.search.delete(0, "end")
            self.category_filter.set(category)
            self.refresh()
            dialog.destroy()

        for category in ["All"] + get_categories():

            theme.create_button(
                container,
                text=category,
                command=lambda c=category:
                    select_category(c)
            ).pack(fill="x", pady=4)

    def show_settings(self):

        user = self.auth.get_current_user()

        messagebox.showinfo(
            "Settings",
            f"Account: {user['username']}\n\n"
            "Application: CypherSafe\n"
            "Version: 1.0\n"
            "Storage: Local SQLite database\n"
            "Encryption: Fernet\n"
            "Password hashing: Argon2id",
            parent=self.winfo_toplevel()
        )

    def logout(self):

        confirmed = messagebox.askyesno(
            "Log Out",
            "Are you sure you want to log out?",
            parent=self.winfo_toplevel()
        )

        if confirmed:

            self.auth.logout()
            self.on_logout()
