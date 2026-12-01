
import customtkinter as ctk

from tkinter import messagebox
from cryptography.fernet import InvalidToken

from ui import theme
from ui.icons import get_icon
from ui.account_dialog import AccountDialog
from categories import get_categories
from vault import VaultManager


def center_window(window, parent):

    window.update_idletasks()
    parent.update_idletasks()

    width = window.winfo_width()
    height = window.winfo_height()

    x = parent.winfo_rootx() + (
        parent.winfo_width() - width
    ) // 2

    y = parent.winfo_rooty() + (
        parent.winfo_height() - height
    ) // 2

    window.geometry(f"+{max(0, x)}+{max(0, y)}")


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

        # ==========================
        # SIDEBAR
        # ==========================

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
            text="",
            image=get_icon("lock", size=42)
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            sidebar,
            text="CypherSafe",
            font=theme.subheading_font(),
            text_color=theme.WHITE
        ).pack(pady=(0, 2))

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
            image=get_icon("logout"),
            compound="left",
            fg_color=theme.DARK_GREEN,
            hover_color=theme.PRIMARY_HOVER,
            font=theme.button_font(),
            height=44,
            corner_radius=8,
            command=self.logout
        ).pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )

        # ==========================
        # MAIN CONTENT
        # ==========================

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

        # ==========================
        # STATISTICS
        # ==========================

        stats = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        stats.pack(fill="x", pady=(0, 20))

        for column in range(3):
            stats.grid_columnconfigure(
                column,
                weight=1,
                uniform="statistics"
            )

        self.total_label = self.stat_card(
            stats, 0, "Total Passwords", "0"
        )

        self.category_count = self.stat_card(
            stats, 1, "Categories", "0"
        )

        self.stat_card(
            stats, 2, "Vault Status", "Unlocked"
        )

        # ==========================
        # SEARCH AND FILTERS
        # ==========================

        toolbar = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        toolbar.pack(fill="x", pady=(0, 15))

        search_container = ctk.CTkFrame(
            toolbar,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.LIGHT_GREY,
            corner_radius=8,
            height=44
        )

        search_container.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        ctk.CTkLabel(
            search_container,
            text="",
            image=get_icon(
                "search",
                color=theme.MUTED_TEXT,
                size=18
            )
        ).pack(
            side="left",
            padx=(12, 5)
        )

        self.search = ctk.CTkEntry(
            search_container,
            placeholder_text="Search passwords...",
            font=theme.label_font(),
            fg_color=theme.WHITE,
            text_color=theme.DARK_GREEN,
            placeholder_text_color=theme.MUTED_TEXT,
            border_width=0,
            height=42
        )

        self.search.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8),
            pady=1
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

        # ==========================
        # PASSWORD TABLE
        # ==========================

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
            [2, 2, 2, 2, 3]
        ):
            self.table.grid_columnconfigure(
                column,
                weight=weight
            )

    # ==========================
    # SIDEBAR NAVIGATION
    # ==========================

    def nav_button(self, parent, text, command):

        icons = {
            "Home": "home",
            "Add Password": "add",
            "Categories": "categories",
            "Settings": "settings"
        }

        ctk.CTkButton(
            parent,
            text=text,
            image=get_icon(icons[text]),
            compound="left",
            command=command,
            fg_color=(
                theme.PRIMARY_HOVER
                if text == "Home"
                else "transparent"
            ),
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            font=theme.label_font(),
            anchor="w",
            height=45,
            corner_radius=8
        ).pack(
            fill="x",
            padx=12,
            pady=4
        )

    # ==========================
    # STATISTIC CARDS
    # ==========================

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
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 5)
        )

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

    # ==========================
    # REFRESH PASSWORD TABLE
    # ==========================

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
                height=42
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

    # ==========================
    # PASSWORD TABLE ROW
    # ==========================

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
                height=52,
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

        button_container = ctk.CTkFrame(
            actions,
            fg_color="transparent"
        )

        button_container.pack(
            expand=True,
            pady=8
        )

        show_button = ctk.CTkButton(
            button_container,
            text="Show",
            width=52,
            height=32,
            corner_radius=6,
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
            padx=3
        )

        ctk.CTkButton(
            button_container,
            text="Edit",
            width=48,
            height=32,
            corner_radius=6,
            fg_color=theme.LIGHT_GREY,
            hover_color=theme.LIGHT_GREEN,
            text_color=theme.DARK_GREEN,
            font=theme.small_font(),
            command=lambda: self.edit_password(entry)
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            button_container,
            text="Delete",
            width=55,
            height=32,
            corner_radius=6,
            fg_color=theme.ERROR,
            hover_color=theme.ERROR_HOVER,
            font=theme.small_font(),
            command=lambda: self.delete_password(entry)
        ).pack(side="left", padx=3)

    # ==========================
    # ADD PASSWORD
    # ==========================

    def add_password(self):

        dialog = AccountDialog(
            self,
            self.vault,
            self.refresh
        )

        center_window(
            dialog,
            self.winfo_toplevel()
        )

    # ==========================
    # EDIT PASSWORD
    # ==========================

    def edit_password(self, entry):

        dialog = AccountDialog(
            self,
            self.vault,
            self.refresh,
            entry=entry
        )

        center_window(
            dialog,
            self.winfo_toplevel()
        )

    # ==========================
    # DELETE PASSWORD
    # ==========================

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

    # ==========================
    # SHOW AND HIDE PASSWORD
    # ==========================

    def toggle_password(self, entry, label, button):

        if button.cget("text") == "Hide":

            label.configure(text="********")
            button.configure(text="Show")
            return

        dialog = ctk.CTkToplevel(self)

        dialog.title("Confirm Master Password")
        dialog.geometry("420x300")
        dialog.resizable(False, False)
        dialog.configure(fg_color=theme.WHITE)
        dialog.transient(self.winfo_toplevel())

        ctk.CTkLabel(
            dialog,
            text="Confirm Master Password",
            font=theme.subheading_font(),
            text_color=theme.DARK_GREEN
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            dialog,
            text="Verify your identity to reveal this password.",
            font=theme.small_font(),
            text_color=theme.MUTED_TEXT,
            wraplength=350
        ).pack(pady=(0, 10))

        password = theme.create_entry(
            dialog,
            placeholder="Enter master password",
            show="*"
        )

        password.pack(
            fill="x",
            padx=30,
            pady=10
        )

        error_label = ctk.CTkLabel(
            dialog,
            text="",
            text_color=theme.ERROR,
            font=theme.small_font(),
            wraplength=350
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

            except InvalidToken:

                error_label.configure(
                    text="Unable to decrypt this password."
                )

                password.delete(0, "end")

            except (PermissionError, ValueError) as error:

                error_label.configure(text=str(error))
                password.delete(0, "end")

        theme.create_button(
            dialog,
            text="Confirm",
            command=confirm
        ).pack(
            fill="x",
            padx=30,
            pady=(10, 5)
        )

        ctk.CTkButton(
            dialog,
            text="Cancel",
            fg_color="transparent",
            hover_color=theme.LIGHT_GREY,
            text_color=theme.DARK_GREEN,
            command=dialog.destroy
        ).pack(
            fill="x",
            padx=30
        )

        password.bind(
            "<Return>",
            lambda event: confirm()
        )

        center_window(
            dialog,
            self.winfo_toplevel()
        )

        dialog.grab_set()
        password.focus_set()

    # ==========================
    # HOME
    # ==========================

    def show_home(self):

        self.search.delete(0, "end")
        self.category_filter.set("All")
        self.refresh()

    # ==========================
    # CATEGORIES
    # ==========================

    def show_categories(self):

        dialog = ctk.CTkToplevel(self)

        dialog.title("Categories")
        dialog.geometry("380x580")
        dialog.resizable(False, False)
        dialog.configure(fg_color=theme.WHITE)
        dialog.transient(self.winfo_toplevel())

        ctk.CTkLabel(
            dialog,
            text="Categories",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            dialog,
            text="Select a category to filter your passwords.",
            font=theme.small_font(),
            text_color=theme.MUTED_TEXT,
            wraplength=330
        ).pack(pady=(0, 10))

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
            ).pack(
                fill="x",
                pady=4
            )

        ctk.CTkButton(
            dialog,
            text="Close",
            fg_color="transparent",
            hover_color=theme.LIGHT_GREY,
            text_color=theme.DARK_GREEN,
            command=dialog.destroy
        ).pack(
            fill="x",
            padx=25,
            pady=(0, 15)
        )

        center_window(
            dialog,
            self.winfo_toplevel()
        )

        dialog.grab_set()

    # ==========================
    # SETTINGS
    # ==========================

    def show_settings(self):

        user = self.auth.get_current_user()

        dialog = ctk.CTkToplevel(self)

        dialog.title("Settings")
        dialog.geometry("440x440")
        dialog.resizable(False, False)
        dialog.configure(fg_color=theme.WHITE)
        dialog.transient(self.winfo_toplevel())

        ctk.CTkLabel(
            dialog,
            text="Settings",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 5)
        )

        ctk.CTkLabel(
            dialog,
            text="Account and application information",
            font=theme.small_font(),
            text_color=theme.MUTED_TEXT
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 20)
        )

        information = [
            ("Account", user["username"]),
            ("Application", "CypherSafe"),
            ("Version", "1.0"),
            ("Storage", "Local SQLite database"),
            ("Encryption", "Fernet"),
            ("Password hashing", "Argon2id")
        ]

        for title, value in information:

            row = ctk.CTkFrame(
                dialog,
                fg_color=theme.LIGHT_GREEN,
                corner_radius=6
            )

            row.pack(
                fill="x",
                padx=25,
                pady=3
            )

            ctk.CTkLabel(
                row,
                text=title,
                font=theme.label_font(),
                text_color=theme.DARK_GREEN
            ).pack(
                side="left",
                padx=12,
                pady=5
            )

            ctk.CTkLabel(
                row,
                text=value,
                font=theme.small_font(),
                text_color=theme.PRIMARY
            ).pack(
                side="right",
                padx=12,
                pady=5
            )

        theme.create_button(
            dialog,
            text="Close",
            command=dialog.destroy
        ).pack(
            fill="x",
            padx=25,
            pady=15
        )

        center_window(
            dialog,
            self.winfo_toplevel()
        )

        dialog.grab_set()

    # ==========================
    # LOGOUT
    # ==========================

    def logout(self):

        confirmed = messagebox.askyesno(
            "Log Out",
            "Are you sure you want to log out?",
            parent=self.winfo_toplevel()
        )

        if confirmed:

            self.auth.logout()
            self.on_logout()
