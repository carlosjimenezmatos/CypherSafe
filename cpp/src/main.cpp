#include <QApplication> 
#include <QMainWindow>
#include <QWidget>
#include <QVBoxLayout>
#include <QHBoxLayout>
#include <QFormLayout>
#include <QLabel>
#include <QLineEdit>
#include <QPushButton>
#include <QTableWidget>
#include <QTableWidgetItem>
#include <QHeaderView>
#include <QComboBox>
#include <QMessageBox>
#include <QDialog>
#include <QDialogButtonBox>
#include <QInputDialog>
#include <QAbstractItemView>
#include <QIcon>
#include <QPainter>
#include <QPainterPath>
#include <QPaintEvent>
#include <QPixmap>
#include <QFontDatabase>
#include <QAction>
#include <cmath>
#include <algorithm>

#include "auth.h"
#include "database.h"
#include "vault.h"
#include "categories.h"
#include "favicon.h"

// ============================================================
// Password visibility icons
// ============================================================

static QIcon eyeIcon(bool visible,
                     const QColor& colour = QColor("#07543F"))
{
    QPixmap pixmap(24, 24);
    pixmap.fill(Qt::transparent);

    QPainter painter(&pixmap);
    painter.setRenderHint(QPainter::Antialiasing);

    QPen pen(colour, 1.8);
    pen.setCapStyle(Qt::RoundCap);
    pen.setJoinStyle(Qt::RoundJoin);

    painter.setPen(pen);
    painter.setBrush(Qt::NoBrush);

    QPainterPath eye;

    eye.moveTo(2, 12);
    eye.cubicTo(7, 3, 17, 3, 22, 12);
    eye.cubicTo(17, 21, 7, 21, 2, 12);

    painter.drawPath(eye);
    painter.drawEllipse(QPointF(12, 12), 3.2, 3.2);

    if (visible) {
        painter.drawLine(QPointF(3, 3), QPointF(21, 21));
    }

    painter.end();

    return QIcon(pixmap);
}

// ============================================================
// Decorative background
// ============================================================

class WaveBackground : public QWidget
{
public:
    explicit WaveBackground(QWidget* parent = nullptr)
        : QWidget(parent)
    {
    }

protected:
    void paintEvent(QPaintEvent*) override
    {
        QPainter painter(this);
        painter.setRenderHint(QPainter::Antialiasing);
        painter.fillRect(rect(), QColor("#FFFFFF"));

        const double w = width();
        const double h = height();

        auto drawWave = [&](double baseline,
                            double amplitude,
                            double phase,
                            const QColor& colour)
        {
            QPainterPath path;

            for (int x = 0; x <= width(); ++x) {

                double y = h * (
                    baseline - amplitude *
                    std::sin(
                        (x / std::max(w, 1.0)) *
                        3.141592653589793 * 3.0 + phase
                    )
                );

                if (x == 0)
                    path.moveTo(x, y);
                else
                    path.lineTo(x, y);
            }

            path.lineTo(w, h);
            path.lineTo(0, h);
            path.closeSubpath();

            painter.fillPath(path, colour);
        };

        drawWave(0.82, 0.065, 0.4, QColor("#E0EFE8"));
        drawWave(0.91, 0.055, 0.1, QColor("#07543F"));
    }
};

// ============================================================
// Main application window
// ============================================================

class CypherSafeWindow : public QMainWindow
{
public:
    CypherSafeWindow()
    {
        setWindowTitle("CypherSafe");
        setWindowIcon(QIcon(":/icons/cyphersafe.ico"));

        resize(1200, 760);
        setMinimumSize(850, 700);

        connect(
            favicons,
            &FaviconManager::iconReady,
            this,
            [this](const QString&) {
                refreshIcons();
            }
        );

        showLogin();
    }

    ~CypherSafeWindow() override
    {
        Auth::logout();
    }

private:

    FaviconManager* favicons = new FaviconManager(this);

    QTableWidget* table = nullptr;
    QLineEdit* searchField = nullptr;
    QComboBox* categoryFilter = nullptr;

    // ========================================================
    // Branding
    // ========================================================

    QLabel* logo()
    {
        QPixmap image(72, 72);
        image.fill(Qt::transparent);

        QPainter painter(&image);
        painter.setRenderHint(QPainter::Antialiasing);

        QPen pen(QColor("#07543F"), 6);
        pen.setCapStyle(Qt::RoundCap);

        painter.setPen(pen);
        painter.setBrush(Qt::NoBrush);

        painter.drawArc(
            QRectF(19, 5, 34, 42),
            0,
            180 * 16
        );

        painter.setPen(Qt::NoPen);
        painter.setBrush(QColor("#07543F"));

        painter.drawRoundedRect(
            QRectF(10, 29, 52, 37), 7, 7
        );

        painter.setBrush(Qt::white);

        painter.drawEllipse(QPointF(36, 43), 4, 4);

        painter.drawRoundedRect(
            QRectF(34, 43, 4, 12), 2, 2
        );

        painter.end();

        QLabel* label = new QLabel();
        label->setPixmap(image);
        label->setAlignment(Qt::AlignCenter);

        return label;
    }

    QLabel* heading(const QString& text)
    {
        QLabel* label = new QLabel(text);

        label->setStyleSheet(
            "font-size: 28px;"
            "font-weight: bold;"
            "color: #07543F;"
        );

        label->setAlignment(Qt::AlignCenter);

        return label;
    }

    QLabel* description(const QString& text)
    {
        QLabel* label = new QLabel(text);

        label->setAlignment(Qt::AlignCenter);
        label->setWordWrap(true);

        label->setStyleSheet(
            "font-size: 14px;"
            "color: #64748B;"
        );

        return label;
    }

    // ========================================================
    // Password fields with embedded eye icons
    // ========================================================

    QLineEdit* passwordField(const QString& placeholder)
    {
        QLineEdit* field = new QLineEdit();

        field->setPlaceholderText(placeholder);
        field->setEchoMode(QLineEdit::Password);

        QAction* toggle = field->addAction(
            eyeIcon(false),
            QLineEdit::TrailingPosition
        );

        toggle->setText("Show password");
        toggle->setToolTip("Show password");

        connect(
            toggle,
            &QAction::triggered,
            field,
            [field, toggle]() {

                bool visible =
                    field->echoMode() == QLineEdit::Password;

                field->setEchoMode(
                    visible
                        ? QLineEdit::Normal
                        : QLineEdit::Password
                );

                toggle->setIcon(eyeIcon(visible));

                toggle->setText(
                    visible ? "Hide password" : "Show password"
                );

                toggle->setToolTip(
                    visible ? "Hide password" : "Show password"
                );
            }
        );

        return field;
    }

    // ========================================================
    // Authentication layout
    // ========================================================

    QVBoxLayout* authenticationLayout()
    {
        QWidget* page = new WaveBackground();

        QVBoxLayout* outer = new QVBoxLayout(page);

        outer->setContentsMargins(20, 20, 20, 70);
        outer->setAlignment(Qt::AlignCenter);

        QWidget* panel = new QWidget();

        panel->setFixedWidth(440);
        panel->setObjectName("authPanel");

        panel->setStyleSheet(
            "QWidget#authPanel {"
            "background-color: #FFFFFF;"
            "border: 1px solid #E5E7EB;"
            "border-radius: 18px;"
            "}"
        );

        QVBoxLayout* layout = new QVBoxLayout(panel);

        layout->setContentsMargins(35, 25, 35, 25);
        layout->setSpacing(12);

        outer->addWidget(panel, 0, Qt::AlignCenter);

        setCentralWidget(page);

        return layout;
    }

    // ========================================================
    // Registration screen
    // ========================================================

    void showSetup()
    {
        QVBoxLayout* layout = authenticationLayout();

        layout->addWidget(logo());
        layout->addWidget(heading("CypherSafe"));

        layout->addWidget(
            description("Create your secure password vault")
        );

        QLineEdit* username = new QLineEdit();
        username->setMaxLength(30);
        username->setPlaceholderText("Enter username");

        QLineEdit* password =
            passwordField("Create master password");

        QLineEdit* confirm =
            passwordField("Confirm master password");

        layout->addWidget(new QLabel("Username"));
        layout->addWidget(username);

        layout->addWidget(new QLabel("Master password"));
        layout->addWidget(password);

        layout->addWidget(new QLabel("Confirm password"));
        layout->addWidget(confirm);

        layout->addWidget(
            description("Use at least 8 characters.")
        );

        QPushButton* create =
            new QPushButton("Create Account");

        QPushButton* back =
            new QPushButton("Back to Login");

        back->setObjectName("secondaryButton");

        layout->addWidget(create);
        layout->addWidget(back);

        connect(
            back,
            &QPushButton::clicked,
            this,
            [this]() {
                showLogin();
            }
        );

        connect(
            create,
            &QPushButton::clicked,
            this,
            [this, username, password, confirm]() {

                if (password->text() != confirm->text()) {

                    QMessageBox::warning(
                        this,
                        "Password mismatch",
                        "The passwords do not match."
                    );

                    return;
                }

                if (!Auth::createAccount(
                    username->text(),
                    password->text()
                )) {

                    QMessageBox::warning(
                        this,
                        "Account creation failed",
                        Auth::lastError()
                    );

                    return;
                }

                QMessageBox::information(
                    this,
                    "Account created",
                    "Your secure vault is ready."
                );

                showLogin();
            }
        );
    }

    // ========================================================
    // Login screen
    // ========================================================

    void showLogin()
    {
        QVBoxLayout* layout = authenticationLayout();

        layout->addWidget(logo());
        layout->addWidget(heading("CypherSafe"));

        layout->addWidget(
            description("Secure your digital life")
        );

        QLineEdit* username = new QLineEdit();
        username->setPlaceholderText("Enter username");

        QLineEdit* password =
            passwordField("Enter master password");

        layout->addWidget(new QLabel("Username"));
        layout->addWidget(username);

        layout->addWidget(new QLabel("Master password"));
        layout->addWidget(password);

        QPushButton* login = new QPushButton("Log In");

        QPushButton* create =
            new QPushButton("Create Account");

        create->setObjectName("secondaryButton");

        layout->addWidget(login);
        layout->addWidget(create);

        connect(
            login,
            &QPushButton::clicked,
            this,
            [this, username, password]() {

                if (!Auth::login(
                    username->text(),
                    password->text()
                )) {

                    QMessageBox::warning(
                        this,
                        "Login failed",
                        Auth::lastError()
                    );

                    password->clear();
                    return;
                }

                showDashboard();
            }
        );

        connect(
            password,
            &QLineEdit::returnPressed,
            login,
            &QPushButton::click
        );

        connect(
            create,
            &QPushButton::clicked,
            this,
            [this]() {
                showSetup();
            }
        );
    }

    // ========================================================
    // Password dashboard
    // ========================================================

    void showDashboard()
    {
    favicons->setOnlineEnabled(true);

    QWidget* page = new QWidget();

        QVBoxLayout* mainLayout = new QVBoxLayout(page);

        mainLayout->setContentsMargins(30, 25, 30, 25);
        mainLayout->setSpacing(18);

        QHBoxLayout* header = new QHBoxLayout();

        QLabel* smallLogo = new QLabel();

        smallLogo->setPixmap(
            QIcon(":/icons/cyphersafe.ico").pixmap(40, 40)
        );

        QLabel* title = new QLabel("CypherSafe");

        title->setStyleSheet(
            "font-size: 28px;"
            "font-weight: bold;"
            "color: #07543F;"
        );

        QLabel* welcome =
            new QLabel("Welcome, " + Auth::username());

        welcome->setTextFormat(Qt::PlainText);

        QPushButton* logout = new QPushButton("Log Out");

        header->addWidget(smallLogo);
        header->addWidget(title);
        header->addStretch();
        header->addWidget(welcome);
        header->addWidget(logout);

        mainLayout->addLayout(header);

        QLabel* sectionTitle = new QLabel("Password Vault");

        sectionTitle->setStyleSheet(
            "font-size: 22px;"
            "font-weight: bold;"
        );

        mainLayout->addWidget(sectionTitle);

        QHBoxLayout* controls = new QHBoxLayout();

        searchField = new QLineEdit();
        searchField->setPlaceholderText("Search accounts...");

        categoryFilter = new QComboBox();

        categoryFilter->addItem("All Categories");
        categoryFilter->addItems(getCategories());

        QPushButton* add =
            new QPushButton("+ Add Account");

        controls->addWidget(searchField, 1);
        controls->addWidget(categoryFilter);
        controls->addWidget(add);

        mainLayout->addLayout(controls);


        table = new QTableWidget();

        table->setIconSize(QSize(24, 24));
        table->setColumnCount(5);

        table->setHorizontalHeaderLabels({
            "Website",
            "Username",
            "Password",
            "Category",
            "Actions"
        });

        table->verticalHeader()->setVisible(false);

        table->setEditTriggers(
            QAbstractItemView::NoEditTriggers
        );

        table->setSelectionBehavior(
            QAbstractItemView::SelectRows
        );

        table->setAlternatingRowColors(true);

        table->horizontalHeader()->setSectionResizeMode(
            QHeaderView::Stretch
        );

        table->horizontalHeader()->setSectionResizeMode(
            4,
            QHeaderView::Fixed
        );

        table->setColumnWidth(4, 245);

        mainLayout->addWidget(table, 1);

        mainLayout->addWidget(
            description("Your stored passwords are encrypted.")
        );

        setCentralWidget(page);


        connect(
            logout,
            &QPushButton::clicked,
            this,
            [this]() {

                favicons->setOnlineEnabled(false);

                Auth::logout();

                table = nullptr;
                searchField = nullptr;
                categoryFilter = nullptr;

                showLogin();
            }
        );

        connect(
            searchField,
            &QLineEdit::textChanged,
            this,
            [this]() {
                refreshTable();
            }
        );

        connect(
            categoryFilter,
            &QComboBox::currentTextChanged,
            this,
            [this]() {
                refreshTable();
            }
        );

        connect(
            add,
            &QPushButton::clicked,
            this,
            [this]() {
                accountDialog();
            }
        );

        refreshTable();
    }

    // ========================================================
    // Update website icons
    // ========================================================

    void refreshIcons()
    {
        if (!table || !Auth::isLoggedIn())
            return;

        for (int row = 0; row < table->rowCount(); ++row) {

            QTableWidgetItem* item = table->item(row, 0);

            if (item) {
                item->setIcon(
                    favicons->getIcon(item->text())
                );
            }
        }
    }

    // ========================================================
    // Refresh password entries
    // ========================================================

    void refreshTable()
    {
        if (!table || !Auth::isLoggedIn())
            return;

        const auto entries = Vault::getEntries(
            searchField->text(),
            categoryFilter->currentText()
        );

        table->setRowCount(0);

        if (!Vault::lastError().isEmpty()) {

            QMessageBox::warning(
                this,
                "Database error",
                Vault::lastError()
            );

            return;
        }

        for (const PasswordEntry& entry : entries) {

            int row = table->rowCount();

            table->insertRow(row);
            table->setRowHeight(row, 58);

            table->setItem(
                row, 0,
                new QTableWidgetItem(
                    favicons->getIcon(entry.website),
                    entry.website
                )
            );

            table->setItem(
                row, 1,
                new QTableWidgetItem(entry.username)
            );

            QTableWidgetItem* passwordItem =
                new QTableWidgetItem("********");

            table->setItem(row, 2, passwordItem);

            table->setItem(
                row, 3,
                new QTableWidgetItem(entry.category)
            );

            QWidget* actions = new QWidget();

            QHBoxLayout* actionLayout =
                new QHBoxLayout(actions);

            actionLayout->setContentsMargins(5, 5, 5, 5);

            QPushButton* show = new QPushButton();

            show->setIcon(
                eyeIcon(false, Qt::white)
            );

            show->setIconSize(QSize(20, 20));
            show->setFixedWidth(42);

            show->setToolTip("Show password");
            show->setAccessibleName("Show password");

            show->setProperty("passwordVisible", false);

            QPushButton* edit = new QPushButton("Edit");

            QPushButton* remove =
                new QPushButton("Delete");

            show->setObjectName("smallButton");
            edit->setObjectName("smallButton");
            remove->setObjectName("deleteButton");

            actionLayout->addWidget(show);
            actionLayout->addWidget(edit);
            actionLayout->addWidget(remove);

            table->setCellWidget(row, 4, actions);

            connect(
                show,
                &QPushButton::clicked,
                actions,
                [this, entry, passwordItem, show]() {

                    bool visible = show->property(
                        "passwordVisible"
                    ).toBool();

                    if (visible) {

                        passwordItem->setText("********");

                        show->setIcon(
                            eyeIcon(false, Qt::white)
                        );

                        show->setProperty(
                            "passwordVisible", false
                        );

                        show->setToolTip("Show password");

                        show->setAccessibleName(
                            "Show password"
                        );

                        return;
                    }

                    bool accepted = false;

                    QString master = QInputDialog::getText(
                        this,
                        "Verify Master Password",
                        "Enter your master password:",
                        QLineEdit::Password,
                        QString(),
                        &accepted
                    );

                    if (!accepted)
                        return;

                    QString password =
                        Vault::revealPassword(
                            entry.id,
                            master
                        );

                    master.clear();

                    if (!Vault::lastError().isEmpty()) {

                        QMessageBox::warning(
                            this,
                            "Verification failed",
                            Vault::lastError()
                        );

                        return;
                    }

                    passwordItem->setText(password);

                    show->setIcon(
                        eyeIcon(true, Qt::white)
                    );

                    show->setProperty(
                        "passwordVisible", true
                    );

                    show->setToolTip("Hide password");

                    show->setAccessibleName(
                        "Hide password"
                    );
                }
            );

            connect(
                edit,
                &QPushButton::clicked,
                actions,
                [this, entry]() {
                    accountDialog(&entry);
                }
            );

            connect(
                remove,
                &QPushButton::clicked,
                actions,
                [this, entry]() {

                    auto answer = QMessageBox::question(
                        this,
                        "Delete Account",
                        "Delete this password entry?",
                        QMessageBox::Yes | QMessageBox::No,
                        QMessageBox::No
                    );

                    if (answer != QMessageBox::Yes)
                        return;

                    if (!Vault::deleteEntry(entry.id)) {

                        QMessageBox::warning(
                            this,
                            "Delete failed",
                            Vault::lastError()
                        );

                        return;
                    }

                    refreshTable();
                }
            );
        }
    }

    // ========================================================
    // Add and edit account dialog
    // ========================================================

    void accountDialog(
        const PasswordEntry* entry = nullptr
    )
    {
        QDialog dialog(this);

        dialog.setWindowTitle(
            entry ? "Edit Account" : "Add Account"
        );

        dialog.setMinimumWidth(450);

        QVBoxLayout* layout = new QVBoxLayout(&dialog);

        QFormLayout* form = new QFormLayout();

        QLineEdit* website = new QLineEdit();
        website->setPlaceholderText("example.com");

        QLineEdit* username = new QLineEdit();
        username->setPlaceholderText("Username or email");

        QLineEdit* password = passwordField(
            entry
                ? "Leave blank to keep password"
                : "Enter password"
        );

        QLabel* category = new QLabel("Other");

        if (entry) {

            website->setText(entry->website);
            username->setText(entry->username);
            category->setText(entry->category);
        }

        form->addRow("Website:", website);
        form->addRow("Username:", username);
        form->addRow("Password:", password);
        form->addRow("Category:", category);

        layout->addLayout(form);

        connect(
            website,
            &QLineEdit::textChanged,
            category,
            [category](const QString& text) {
                category->setText(categoriseWebsite(text));
            }
        );

        QDialogButtonBox* buttons =
            new QDialogButtonBox(
                QDialogButtonBox::Save |
                QDialogButtonBox::Cancel
            );

        layout->addWidget(buttons);

        connect(
            buttons,
            &QDialogButtonBox::rejected,
            &dialog,
            &QDialog::reject
        );

        connect(
            buttons,
            &QDialogButtonBox::accepted,
            &dialog,
            [&]() {

                bool success;

                if (entry) {

                    success = Vault::updateEntry(
                        entry->id,
                        website->text(),
                        username->text(),
                        password->text()
                    );

                } else {

                    success = Vault::addEntry(
                        website->text(),
                        username->text(),
                        password->text()
                    );
                }

                if (!success) {

                    QMessageBox::warning(
                        &dialog,
                        "Unable to save",
                        Vault::lastError()
                    );

                    return;
                }

                dialog.accept();
            }
        );

        if (dialog.exec() == QDialog::Accepted) {
            refreshTable();
        }
    }
};

// ============================================================
// Application entry point
// ============================================================

int main(int argc, char* argv[])
{
    QApplication app(argc, argv);

    app.setApplicationName("CypherSafe");
    app.setApplicationVersion("2.0.0");

    app.setWindowIcon(
        QIcon(":/icons/cyphersafe.ico")
    );

    app.setStyle("Fusion");

    QFont font;

    if (QFontDatabase::families().contains("Inter")) {
        font.setFamily("Inter");
    } else {
        font.setFamily("Segoe UI");
    }

    app.setFont(font);

    app.setStyleSheet(R"(

        QWidget {
            font-size: 14px;
            color: #172B26;
        }

        QMainWindow {
            background-color: #F3F6F5;
        }

        QLineEdit, QComboBox {
            background-color: #FFFFFF;
            border: 1px solid #D1D5DB;
            border-radius: 7px;
            padding: 10px;
            min-height: 22px;
        }

        QLineEdit:focus, QComboBox:focus {
            border: 2px solid #07543F;
        }

        QPushButton {
            background-color: #07543F;
            color: #FFFFFF;
            border: none;
            border-radius: 7px;
            padding: 10px 16px;
            font-weight: 600;
        }

        QPushButton:hover {
            background-color: #096B50;
        }

        QPushButton:pressed {
            background-color: #043D2D;
        }

        QPushButton#secondaryButton {
            background-color: #E5E7EB;
            color: #07543F;
        }

        QPushButton#secondaryButton:hover {
            background-color: #D1D5DB;
        }

        QPushButton#smallButton {
            padding: 8px;
        }

        QPushButton#deleteButton {
            background-color: #B91C1C;
            padding: 8px;
        }

        QPushButton#deleteButton:hover {
            background-color: #991B1B;
        }

        QTableWidget {
            background-color: #FFFFFF;
            alternate-background-color: #F4F7F6;
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            gridline-color: #E5E7EB;
            selection-background-color: #D1FAE5;
            selection-color: #172B26;
        }

        QHeaderView::section {
            background-color: #07543F;
            color: #FFFFFF;
            padding: 12px;
            font-weight: bold;
            border: none;
        }

        QDialog {
            background-color: #FFFFFF;
        }

    )");

    if (!Database::initialize()) {

        QMessageBox::critical(
            nullptr,
            "Database Error",
            Database::lastError()
        );

        return 1;
    }

    int result;

    {
        CypherSafeWindow window;
        window.show();

        result = app.exec();
    }

    Database::close();

    return result;
}
