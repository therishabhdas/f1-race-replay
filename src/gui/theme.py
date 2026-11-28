"""Centralized F1-inspired theme constants and Qt styling helpers."""

from __future__ import annotations

from typing import Iterable

from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication

# Base palette
COLOR_BACKGROUND = "#15151E"
COLOR_SURFACE = "#1D1D27"
COLOR_SURFACE_RAISED = "#252630"
COLOR_BORDER = "#3A3B45"
COLOR_PRIMARY_TEXT = "#F5F5F6"
COLOR_SECONDARY_TEXT = "#A1A1AA"
COLOR_ACCENT_RED = "#E10600"

# Semantic colours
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

# Typography candidates in preference order
PRIMARY_FONT_FAMILIES = ("Titillium Web", "Arial", "Segoe UI")
MONO_FONT_FAMILIES = ("Consolas", "Courier New")

_DEFAULT_PRIMARY_FALLBACK = "Arial"
_DEFAULT_MONO_FALLBACK = "Consolas"


def _resolve_font_family(candidates: Iterable[str], fallback: str) -> str:
    """Return the first installed font family from candidates, or a safe fallback."""
    if QGuiApplication.instance() is None:
        return fallback

    available = {family.lower(): family for family in QFontDatabase.families()}
    for candidate in candidates:
        matched = available.get(candidate.lower())
        if matched:
            return matched
    return fallback


def get_primary_font_family() -> str:
    """Resolve the primary UI font family based on system font availability."""
    fallback = _DEFAULT_PRIMARY_FALLBACK
    if QGuiApplication.instance() is not None:
        system_family = QFontDatabase.systemFont(QFontDatabase.GeneralFont).family()
        if system_family:
            fallback = system_family
    return _resolve_font_family(PRIMARY_FONT_FAMILIES, fallback=fallback)


def get_monospace_font_family() -> str:
    """Resolve the monospace font family based on system font availability."""
    fallback = _DEFAULT_MONO_FALLBACK
    if QGuiApplication.instance() is not None:
        fixed_family = QFontDatabase.systemFont(QFontDatabase.FixedFont).family()
        if fixed_family:
            fallback = fixed_family
    return _resolve_font_family(MONO_FONT_FAMILIES, fallback=fallback)


def get_theme_palette() -> dict[str, dict[str, str | list[str]]]:
    """Return centralized colours and typography for Qt, Arcade, and Matplotlib."""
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
            "primary": get_primary_font_family(),
            "monospace": get_monospace_font_family(),
            "primary_fallbacks": list(PRIMARY_FONT_FAMILIES),
            "monospace_fallbacks": list(MONO_FONT_FAMILIES),
        },
    }


def build_application_palette() -> QPalette:
    """Create a dark QPalette matching the centralized F1 base palette."""
    palette = QPalette()

    bg = QColor(COLOR_BACKGROUND)
    surface = QColor(COLOR_SURFACE)
    raised = QColor(COLOR_SURFACE_RAISED)
    border = QColor(COLOR_BORDER)
    text = QColor(COLOR_PRIMARY_TEXT)
    muted = QColor(COLOR_SECONDARY_TEXT)
    accent = QColor(COLOR_ACCENT_RED)
    link = QColor(COLOR_WET)

    for group in (QPalette.Active, QPalette.Inactive):
        palette.setColor(group, QPalette.Window, bg)
        palette.setColor(group, QPalette.WindowText, text)
        palette.setColor(group, QPalette.Base, surface)
        palette.setColor(group, QPalette.AlternateBase, raised)
        palette.setColor(group, QPalette.ToolTipBase, raised)
        palette.setColor(group, QPalette.ToolTipText, text)
        palette.setColor(group, QPalette.PlaceholderText, muted)
        palette.setColor(group, QPalette.Text, text)
        palette.setColor(group, QPalette.Button, surface)
        palette.setColor(group, QPalette.ButtonText, text)
        palette.setColor(group, QPalette.BrightText, text)
        palette.setColor(group, QPalette.Highlight, accent)
        palette.setColor(group, QPalette.HighlightedText, text)
        palette.setColor(group, QPalette.Link, link)
        palette.setColor(group, QPalette.Light, raised)
        palette.setColor(group, QPalette.Midlight, border)
        palette.setColor(group, QPalette.Mid, border)
        palette.setColor(group, QPalette.Dark, bg)
        palette.setColor(group, QPalette.Shadow, bg)

    palette.setColor(QPalette.Disabled, QPalette.Window, bg)
    palette.setColor(QPalette.Disabled, QPalette.WindowText, muted)
    palette.setColor(QPalette.Disabled, QPalette.Base, bg)
    palette.setColor(QPalette.Disabled, QPalette.AlternateBase, surface)
    palette.setColor(QPalette.Disabled, QPalette.Text, muted)
    palette.setColor(QPalette.Disabled, QPalette.Button, bg)
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, muted)
    palette.setColor(QPalette.Disabled, QPalette.Highlight, raised)
    palette.setColor(QPalette.Disabled, QPalette.HighlightedText, muted)

    return palette


def build_application_stylesheet(primary_font: str | None = None) -> str:
    """Build the widget-specific Qt stylesheet using centralized theme tokens."""
    font_family = primary_font or get_primary_font_family()
    safe_font = font_family.replace('"', "")

    return f"""
QMainWindow, QDialog, QMessageBox, QProgressDialog {{
    background-color: {COLOR_BACKGROUND};
    color: {COLOR_PRIMARY_TEXT};
    font-family: "{safe_font}";
}}

QLabel {{
    color: {COLOR_PRIMARY_TEXT};
    background-color: transparent;
}}

QLabel:disabled {{
    color: {COLOR_SECONDARY_TEXT};
}}

QFrame[frameShape="4"], QFrame[frameShape="5"] {{
    background-color: {COLOR_BORDER};
    border: none;
}}

QGroupBox {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    margin-top: 12px;
    padding-top: 8px;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 4px;
    color: {COLOR_PRIMARY_TEXT};
    background-color: {COLOR_BACKGROUND};
}}

QPushButton {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    padding: 6px 12px;
}}

QPushButton:hover {{
    background-color: {COLOR_SURFACE_RAISED};
    border-color: {COLOR_SECONDARY_TEXT};
}}

QPushButton:pressed {{
    background-color: {COLOR_BORDER};
    border-color: {COLOR_ACCENT_RED};
}}

QPushButton:default {{
    border-color: {COLOR_ACCENT_RED};
}}

QPushButton:focus {{
    border: 1px solid {COLOR_ACCENT_RED};
}}

QPushButton:disabled {{
    background-color: {COLOR_BACKGROUND};
    color: {COLOR_SECONDARY_TEXT};
    border-color: {COLOR_SURFACE_RAISED};
}}

QComboBox {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    padding: 4px 8px;
}}

QComboBox:hover {{
    background-color: {COLOR_SURFACE_RAISED};
    border-color: {COLOR_SECONDARY_TEXT};
}}

QComboBox:focus {{
    border: 1px solid {COLOR_ACCENT_RED};
}}

QComboBox:disabled {{
    background-color: {COLOR_BACKGROUND};
    color: {COLOR_SECONDARY_TEXT};
    border-color: {COLOR_SURFACE_RAISED};
}}

QComboBox QAbstractItemView {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    selection-background-color: {COLOR_ACCENT_RED};
    selection-color: {COLOR_PRIMARY_TEXT};
}}

QLineEdit, QTextEdit, QPlainTextEdit, QTextBrowser {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    padding: 4px 8px;
    selection-background-color: {COLOR_ACCENT_RED};
    selection-color: {COLOR_PRIMARY_TEXT};
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QTextBrowser:focus {{
    border: 1px solid {COLOR_ACCENT_RED};
}}

QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled {{
    background-color: {COLOR_BACKGROUND};
    color: {COLOR_SECONDARY_TEXT};
    border-color: {COLOR_SURFACE_RAISED};
}}

QTreeWidget, QTreeView, QTableWidget, QTableView, QListWidget, QListView {{
    background-color: {COLOR_SURFACE};
    alternate-background-color: {COLOR_SURFACE_RAISED};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    selection-background-color: {COLOR_ACCENT_RED};
    selection-color: {COLOR_PRIMARY_TEXT};
}}

QTreeWidget:focus, QTreeView:focus, QTableWidget:focus, QTableView:focus, QListWidget:focus, QListView:focus {{
    border: 1px solid {COLOR_ACCENT_RED};
}}

QTreeView::item, QTableView::item, QListView::item {{
    padding: 4px 6px;
}}

QTreeView::item:hover, QTableView::item:hover, QListView::item:hover {{
    background-color: {COLOR_SURFACE_RAISED};
}}

QTreeView::item:selected, QTableView::item:selected, QListView::item:selected {{
    background-color: {COLOR_ACCENT_RED};
    color: {COLOR_PRIMARY_TEXT};
}}

QHeaderView::section {{
    background-color: {COLOR_SURFACE_RAISED};
    color: {COLOR_SECONDARY_TEXT};
    border: none;
    border-bottom: 1px solid {COLOR_BORDER};
    border-right: 1px solid {COLOR_BORDER};
    padding: 5px 8px;
    font-weight: bold;
}}

QHeaderView::section:last {{
    border-right: none;
}}

QScrollArea {{
    background-color: {COLOR_BACKGROUND};
    border: none;
}}

QScrollBar:vertical {{
    background-color: {COLOR_BACKGROUND};
    width: 10px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLOR_BORDER};
    min-height: 24px;
    border-radius: 3px;
    margin: 2px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLOR_SECONDARY_TEXT};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: none;
    border: none;
    height: 0px;
}}

QScrollBar:horizontal {{
    background-color: {COLOR_BACKGROUND};
    height: 10px;
    margin: 0px;
}}

QScrollBar::handle:horizontal {{
    background-color: {COLOR_BORDER};
    min-width: 24px;
    border-radius: 3px;
    margin: 2px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {COLOR_SECONDARY_TEXT};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: none;
    border: none;
    width: 0px;
}}

QStatusBar {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_SECONDARY_TEXT};
    border-top: 1px solid {COLOR_BORDER};
}}

QStatusBar::item {{
    border: none;
}}

QProgressBar {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: {COLOR_ACCENT_RED};
    border-radius: 3px;
}}

QCheckBox {{
    color: {COLOR_PRIMARY_TEXT};
    spacing: 6px;
}}

QCheckBox:disabled {{
    color: {COLOR_SECONDARY_TEXT};
}}

QCheckBox::indicator {{
    width: 14px;
    height: 14px;
    border: 1px solid {COLOR_BORDER};
    border-radius: 2px;
    background-color: {COLOR_SURFACE};
}}

QCheckBox::indicator:hover {{
    border-color: {COLOR_SECONDARY_TEXT};
}}

QCheckBox::indicator:focus {{
    border-color: {COLOR_ACCENT_RED};
}}

QCheckBox::indicator:checked {{
    background-color: {COLOR_ACCENT_RED};
    border-color: {COLOR_ACCENT_RED};
}}

QTabWidget::pane {{
    border: 1px solid {COLOR_BORDER};
    background-color: {COLOR_BACKGROUND};
}}

QTabBar::tab {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_SECONDARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    padding: 6px 12px;
}}

QTabBar::tab:hover {{
    background-color: {COLOR_SURFACE_RAISED};
    color: {COLOR_PRIMARY_TEXT};
}}

QTabBar::tab:selected {{
    background-color: {COLOR_SURFACE_RAISED};
    color: {COLOR_PRIMARY_TEXT};
    border-bottom: 2px solid {COLOR_ACCENT_RED};
}}

QTabBar::tab:focus {{
    border-color: {COLOR_ACCENT_RED};
}}

QToolTip {{
    background-color: {COLOR_SURFACE_RAISED};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
    padding: 4px 6px;
}}

QMenu {{
    background-color: {COLOR_SURFACE};
    color: {COLOR_PRIMARY_TEXT};
    border: 1px solid {COLOR_BORDER};
}}

QMenu::item:selected {{
    background-color: {COLOR_ACCENT_RED};
    color: {COLOR_PRIMARY_TEXT};
}}
""".strip()


def apply_application_theme(app: QApplication | None = None) -> QApplication | None:
    """Apply the global F1 palette, font, and stylesheet to the QApplication."""
    target_app = app if app is not None else QApplication.instance()
    if target_app is None:
        return None

    primary_font = get_primary_font_family()
    current_size = target_app.font().pointSize()
    font = QFont(primary_font, current_size if current_size > 0 else 10)

    target_app.setPalette(build_application_palette())
    target_app.setFont(font)
    target_app.setStyleSheet(build_application_stylesheet(primary_font=primary_font))
    return target_app
