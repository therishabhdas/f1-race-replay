from PySide6.QtGui import QColor, QFontDatabase, QPalette
from PySide6.QtWidgets import QApplication


COLOR_BACKGROUND = "#15151E"
COLOR_SURFACE = "#1D1D27"
COLOR_SURFACE_RAISED = "#252630"
COLOR_BORDER = "#3A3B45"
COLOR_PRIMARY_TEXT = "#F5F5F6"
COLOR_SECONDARY_TEXT = "#A1A1AA"
COLOR_ACCENT_RED = "#E10600"

COLOR_SESSION_BEST = "#B027C9"
COLOR_PERSONAL_BEST = "#27C93F"
COLOR_SOFT = "#FF3333"
COLOR_MEDIUM = "#FFD700"
COLOR_HARD = "#F5F5F6"
COLOR_INTERMEDIATE = "#43B02A"
COLOR_WET = "#0072CE"
COLOR_YELLOW_FLAG = "#FFD700"
COLOR_RED_FLAG = "#E10600"
COLOR_SAFETY_CAR = "#FF8C00"

PRIMARY_FONT_FAMILIES = ("Titillium Web", "Arial", "Segoe UI")
MONOSPACE_FONT_FAMILIES = ("Consolas", "Courier New")


def get_theme_palette():
    return {
        "colors": {
            "background": COLOR_BACKGROUND,
            "surface": COLOR_SURFACE,
            "surface_raised": COLOR_SURFACE_RAISED,
            "border": COLOR_BORDER,
            "primary_text": COLOR_PRIMARY_TEXT,
            "secondary_text": COLOR_SECONDARY_TEXT,
            "accent_red": COLOR_ACCENT_RED,
            "session_best": COLOR_SESSION_BEST,
            "personal_best": COLOR_PERSONAL_BEST,
            "soft": COLOR_SOFT,
            "medium": COLOR_MEDIUM,
            "hard": COLOR_HARD,
            "intermediate": COLOR_INTERMEDIATE,
            "wet": COLOR_WET,
            "yellow_flag": COLOR_YELLOW_FLAG,
            "red_flag": COLOR_RED_FLAG,
            "safety_car": COLOR_SAFETY_CAR,
        },
        "typography": {
            "primary": PRIMARY_FONT_FAMILIES,
            "monospace": MONOSPACE_FONT_FAMILIES,
        },
    }


def _available_font_families(families):
    installed = {
        family.casefold(): family
        for family in QFontDatabase().families()
    }
    return [
        installed[family.casefold()]
        for family in families
        if family.casefold() in installed
    ]


def apply_application_theme(app=None):
    if app is None:
        app = QApplication.instance()
    if app is None:
        raise RuntimeError("A QApplication instance is required to apply the theme.")
    if not isinstance(app, QApplication):
        raise TypeError("app must be a QApplication instance.")

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(COLOR_BACKGROUND))
    palette.setColor(QPalette.WindowText, QColor(COLOR_PRIMARY_TEXT))
    palette.setColor(QPalette.Base, QColor(COLOR_SURFACE))
    palette.setColor(QPalette.AlternateBase, QColor(COLOR_SURFACE_RAISED))
    palette.setColor(QPalette.ToolTipBase, QColor(COLOR_SURFACE_RAISED))
    palette.setColor(QPalette.ToolTipText, QColor(COLOR_PRIMARY_TEXT))
    palette.setColor(QPalette.Text, QColor(COLOR_PRIMARY_TEXT))
    palette.setColor(QPalette.Button, QColor(COLOR_SURFACE_RAISED))
    palette.setColor(QPalette.ButtonText, QColor(COLOR_PRIMARY_TEXT))
    palette.setColor(QPalette.BrightText, QColor(COLOR_PRIMARY_TEXT))
    palette.setColor(QPalette.Highlight, QColor(COLOR_ACCENT_RED))
    palette.setColor(QPalette.HighlightedText, QColor(COLOR_PRIMARY_TEXT))
    palette.setColor(QPalette.Link, QColor(COLOR_ACCENT_RED))
    palette.setColor(QPalette.PlaceholderText, QColor(COLOR_SECONDARY_TEXT))
    app.setPalette(palette)

    primary_families = _available_font_families(PRIMARY_FONT_FAMILIES)
    if primary_families:
        font = app.font()
        font.setFamilies(primary_families)
        app.setFont(font)

    app.setStyleSheet(f"""
        QMainWindow, QDialog {{
            background-color: {COLOR_BACKGROUND};
            color: {COLOR_PRIMARY_TEXT};
        }}
        QLabel, QCheckBox, QRadioButton, QGroupBox {{
            color: {COLOR_PRIMARY_TEXT};
        }}
        QPushButton {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            border-radius: 3px;
            padding: 5px 10px;
        }}
        QPushButton:hover {{
            background-color: {COLOR_SURFACE};
        }}
        QPushButton:focus {{
            border: 1px solid {COLOR_ACCENT_RED};
        }}
        QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit,
        QTextEdit, QPlainTextEdit, QTreeWidget, QTableWidget, QListWidget {{
            background-color: {COLOR_SURFACE};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            selection-background-color: {COLOR_ACCENT_RED};
            selection-color: {COLOR_PRIMARY_TEXT};
        }}
        QComboBox:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus,
        QDateEdit:focus, QTimeEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
        QTreeWidget:focus, QTableWidget:focus, QListWidget:focus {{
            border: 1px solid {COLOR_ACCENT_RED};
        }}
        QHeaderView::section {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            padding: 4px;
        }}
        QMenuBar, QMenu {{
            background-color: {COLOR_SURFACE};
            color: {COLOR_PRIMARY_TEXT};
        }}
        QMenu::item:selected, QMenuBar::item:selected {{
            background-color: {COLOR_SURFACE_RAISED};
        }}
        QStatusBar {{
            background-color: {COLOR_SURFACE};
            color: {COLOR_SECONDARY_TEXT};
        }}
        QToolTip {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
        }}

        /* Race Selection Screen Specific Styles */
        QWidget#header {{
            background-color: {COLOR_SURFACE};
            border-bottom: 1px solid {COLOR_BORDER};
        }}
        QLabel#window-title {{
            font-size: 22px;
            font-weight: 600;
            color: {COLOR_PRIMARY_TEXT};
        }}
        QWidget#selection-bar {{
            background-color: {COLOR_SURFACE};
            border-bottom: 1px solid {COLOR_BORDER};
        }}
        QLabel.selector-label {{
            color: {COLOR_SECONDARY_TEXT};
            font-size: 12px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        QComboBox#season-combo, QComboBox#race-combo {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            border-radius: 3px;
            padding: 6px 12px;
            min-height: 24px;
        }}
        QComboBox#season-combo:hover, QComboBox#race-combo:hover {{
            border-color: {COLOR_ACCENT_RED};
        }}
        QComboBox#season-combo:focus, QComboBox#race-combo:focus {{
            border: 1px solid {COLOR_ACCENT_RED};
        }}
        QComboBox#season-combo::drop-down, QComboBox#race-combo::drop-down {{
            border: none;
            width: 24px;
        }}
        QComboBox#season-combo::down-arrow, QComboBox#race-combo::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid {COLOR_PRIMARY_TEXT};
            margin-right: 8px;
        }}
        QPushButton#secondary-button {{
            background-color: transparent;
            color: {COLOR_SECONDARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            border-radius: 3px;
            padding: 6px 16px;
            font-size: 13px;
        }}
        QPushButton#secondary-button:hover {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border-color: {COLOR_BORDER};
        }}
        QPushButton#secondary-button:focus {{
            border: 1px solid {COLOR_ACCENT_RED};
        }}
        QLabel.section-header {{
            color: {COLOR_SECONDARY_TEXT};
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            padding-bottom: 4px;
            border-bottom: 1px solid {COLOR_BORDER};
        }}
        QPushButton.session-button {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            border-radius: 3px;
            padding: 10px 16px;
            text-align: left;
            font-size: 13px;
        }}
        QPushButton.session-button:hover {{
            background-color: {COLOR_SURFACE};
            border-color: {COLOR_ACCENT_RED};
        }}
        QPushButton.session-button:focus {{
            border: 1px solid {COLOR_ACCENT_RED};
        }}
        QLabel.empty-state {{
            color: {COLOR_SECONDARY_TEXT};
            font-size: 13px;
            padding: 24px;
        }}
        QTreeWidget {{
            background-color: {COLOR_SURFACE};
            alternate-background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_PRIMARY_TEXT};
            border: 1px solid {COLOR_BORDER};
            outline: none;
        }}
        QTreeWidget::item {{
            padding: 8px 12px;
            border: none;
        }}
        QTreeWidget::item:selected {{
            background-color: {COLOR_ACCENT_RED};
            color: {COLOR_PRIMARY_TEXT};
        }}
        QTreeWidget::item:hover:!selected {{
            background-color: {COLOR_SURFACE_RAISED};
        }}
        QHeaderView::section {{
            background-color: {COLOR_SURFACE_RAISED};
            color: {COLOR_SECONDARY_TEXT};
            border: none;
            border-bottom: 1px solid {COLOR_BORDER};
            padding: 8px 12px;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
    """)
