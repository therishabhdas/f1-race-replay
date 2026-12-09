from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QPushButton, QTreeWidget, QTreeWidgetItem, QMessageBox
)
from PySide6.QtWidgets import QProgressDialog
from PySide6.QtCore import QThread, Signal, Qt, QTimer
#from PySide6.QtGui import QPixmap, QFont
import sys
import os
import subprocess
import tempfile
import uuid
from datetime import datetime, timezone
from src.f1_data import get_race_weekends_by_year, get_race_weekends_by_place, get_all_unique_race_names, load_session
from src.gui.settings_dialog import SettingsDialog
from src.gui.f1tv_login_dialog import F1TVLoginDialog, prompt_sign_in
from src.gui.theme import apply_application_theme
from src.lib.season import get_season

# Worker thread to fetch schedule without blocking UI
class FetchScheduleWorker(QThread):
    result = Signal(object)
    error = Signal(str)

    def __init__(self, year, parent=None):
        super().__init__(parent)
        self.year = year

    def run(self): #check
        try:
            # enable cache if available in project
            try:
                from src.f1_data import enable_cache
                enable_cache()
            except Exception:
                pass
            events = get_race_weekends_by_year(self.year)
            self.result.emit(events)
        except Exception as e:
            self.error.emit(str(e))

class RaceSelectionWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        apply_application_theme()
        self.worker = None
        self.loading_session = False
        self.selected_session_title = None
        self.current_year = get_season()
        self.selected_year = self.current_year

        self.setWindowTitle("F1 Race Replay - Session Selection")
        self._setup_ui()
        self.resize(1000, 700)
        self.setMinimumSize(800, 600)
        self.setWindowState(self.windowState())
        QTimer.singleShot(0, lambda: prompt_sign_in(self))

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header = self._create_header()
        main_layout.addWidget(header)

        # Selection bar
        selection_bar = self._create_selection_bar()
        main_layout.addWidget(selection_bar)

        # Main content: left = schedule, right = session list
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(16)

        # Schedule tree (left)
        self.schedule_tree = QTreeWidget()
        self.schedule_tree.setHeaderLabels(["Round", "Grand Prix", "Circuit", "Date"])
        self.schedule_tree.setRootIsDecorated(False)
        self.schedule_tree.setAlternatingRowColors(True)
        self.schedule_tree.setUniformRowHeights(True)
        self.schedule_tree.setSelectionMode(QTreeWidget.SingleSelection)
        self.schedule_tree.setSelectionBehavior(QTreeWidget.SelectRows)
        self.schedule_tree.setFocusPolicy(Qt.StrongFocus)
        self.schedule_tree.setColumnWidth(0, 60)
        self.schedule_tree.setColumnWidth(1, 280)
        self.schedule_tree.setColumnWidth(2, 220)
        self.schedule_tree.setColumnWidth(3, 140)
        content_layout.addWidget(self.schedule_tree, 3)

        # Session panel (right)
        self.session_panel = QWidget()
        self.session_panel.setFixedWidth(280)
        self.session_panel_layout = QVBoxLayout(self.session_panel)
        self.session_panel_layout.setContentsMargins(0, 0, 0, 0)
        self.session_panel_layout.setSpacing(12)
        self.session_panel_layout.setAlignment(Qt.AlignTop)

        header_lbl = QLabel("SESSIONS")
        header_lbl.setProperty("class", "section-header")
        self.session_panel_layout.addWidget(header_lbl)

        self.session_list_container = QWidget()
        self.session_list_layout = QVBoxLayout(self.session_list_container)
        self.session_list_layout.setContentsMargins(0, 0, 0, 0)
        self.session_list_layout.setSpacing(8)
        self.session_list_layout.setAlignment(Qt.AlignTop)
        self.session_panel_layout.addWidget(self.session_list_container)

        self.session_panel_layout.addStretch()

        content_layout.addWidget(self.session_panel, 0)

        main_layout.addWidget(content_widget, 1)

        # connect click handler
        self.schedule_tree.itemClicked.connect(self.on_race_clicked)

        # Load initial schedule
        self.session_panel.hide()
        self.load_schedule(year=self.current_year)

    def _create_header(self):
        header = QWidget()
        header.setObjectName("header")
        header.setFixedHeight(72)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(16)

        # Title
        title = QLabel("F1 Race Replay")
        title.setObjectName("window-title")
        layout.addWidget(title)

        layout.addStretch()

        # Secondary actions
        self.login_btn = QPushButton("F1TV Sign In")
        self.login_btn.setObjectName("secondary-button")
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.setFixedHeight(36)
        self.login_btn.clicked.connect(self.open_f1tv_login)
        layout.addWidget(self.login_btn)

        self.settings_btn = QPushButton("Settings")
        self.settings_btn.setObjectName("secondary-button")
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        self.settings_btn.setFixedHeight(36)
        self.settings_btn.clicked.connect(self.open_settings)
        layout.addWidget(self.settings_btn)

        return header

    def _create_selection_bar(self):
        bar = QWidget()
        bar.setObjectName("selection-bar")
        bar.setFixedHeight(56)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(24)

        # Year selector
        year_group = QWidget()
        year_layout = QHBoxLayout(year_group)
        year_layout.setContentsMargins(0, 0, 0, 0)
        year_layout.setSpacing(10)

        year_label = QLabel("Season")
        year_label.setObjectName("selector-label")
        year_layout.addWidget(year_label)

        self.year_combo = QComboBox()
        self.year_combo.setObjectName("season-combo")
        self.year_combo.addItem("All Seasons")
        for year in range(2018, self.current_year + 1):
            self.year_combo.addItem(str(year))
        self.year_combo.setCurrentText(str(self.current_year))
        self.year_combo.currentTextChanged.connect(self.load_by_year)
        self.year_combo.setMinimumWidth(140)
        year_layout.addWidget(self.year_combo)

        layout.addWidget(year_group)

        # Race selector
        race_group = QWidget()
        race_layout = QHBoxLayout(race_group)
        race_layout.setContentsMargins(0, 0, 0, 0)
        race_layout.setSpacing(10)

        race_label = QLabel("Grand Prix")
        race_label.setObjectName("selector-label")
        race_layout.addWidget(race_label)

        self.place_combo = QComboBox()
        self.place_combo.setObjectName("race-combo")
        self.place_combo.addItem("All Races")
        self.place_combo.addItems(get_all_unique_race_names())
        self.place_combo.currentTextChanged.connect(self.load_by_place)
        self.place_combo.setMinimumWidth(280)
        race_layout.addWidget(self.place_combo)

        layout.addWidget(race_group)

        layout.addStretch()

        return bar

    def load_schedule(self, year=None, events=None):
        if self.loading_session:
            return

        self.schedule_tree.clear()
        try:
            self.session_panel.hide()
        except Exception:
            pass

        # Race filter
        if events is not None:
            self.populate_schedule(events)
            self.loading_session = False
            return

        # Year filter
        if year is not None:
            self.loading_session = True
            self.worker = FetchScheduleWorker(int(year))
            self.worker.result.connect(self.populate_schedule)
            self.worker.error.connect(self.show_error)
            self.worker.start()
            return

        self.loading_session = False

    def load_by_year(self, year_text):
        if self.loading_session:
            return

        # Reset race filter
        if year_text != "All Seasons":
            self.place_combo.blockSignals(True)
            self.place_combo.setCurrentText("All Races")
            self.place_combo.blockSignals(False)

        if year_text == "All Seasons":
            self.selected_year = None
            self.schedule_tree.clear()
            return

        if not year_text.isdigit():
            return

        self.selected_year = int(year_text)
        self.load_schedule(year=self.selected_year)

    def load_by_place(self, race_name):
        if race_name == "All Races":
            if self.selected_year is not None:
                self.load_schedule(year=self.selected_year)
            return

        # Reset year filter
        self.year_combo.blockSignals(True)
        self.year_combo.setCurrentText("All Seasons")
        self.year_combo.blockSignals(False)
        self.selected_year = None

        self.schedule_tree.clear()

        events = get_race_weekends_by_place(race_name)
        self.load_schedule(events=events)

    def populate_schedule(self, events):
        for event in events:
            round_str = str(event.get("round_number", ""))
            name = str(event.get("event_name", ""))
            country = str(event.get("country", ""))
            date = str(event.get("date", ""))

            event_item = QTreeWidgetItem([round_str, name, country, date])
            event_item.setData(0, Qt.UserRole, event)
            self.schedule_tree.addTopLevelItem(event_item)

        try:
            self.schedule_tree.resizeColumnToContents(0)
            self.schedule_tree.resizeColumnToContents(1)
        except Exception:
            pass

        self.loading_session = False

    def on_race_clicked(self, item, column):
        ev = item.data(0, Qt.UserRole)
        try:
            self.session_panel.show()
        except Exception:
            pass

        ev_type = (ev.get("type") or "").lower()
        sessions = ["Qualifying", "Race"]

        session_dates = ev.get("session_dates", {})

        if session_dates:
            if "Practice 1" in session_dates:
                sessions.append("FP1")
            if "Practice 2" in session_dates:
                sessions.append("FP2")
            if "Practice 3" in session_dates:
                sessions.append("FP3")
            if "Sprint Shootout" in session_dates or "Sprint Qualifying" in session_dates:
                sessions.append("Sprint Qualifying")
            elif "sprint" in ev_type:
                sessions.append("Sprint Qualifying")

            if "Sprint" in session_dates or "sprint" in ev_type:
                sessions.append("Sprint")
        else:
            if "sprint" in ev_type:
                sessions.extend(["FP1", "Sprint Qualifying", "FP2", "Sprint"])
            else:
                sessions.extend(["FP1", "FP2", "FP3"])

        sessions = list(dict.fromkeys(sessions))

        def get_session_date(s_name):
            if not session_dates:
                return ""
            if s_name == "FP1": return session_dates.get("Practice 1", "")
            if s_name == "FP2": return session_dates.get("Practice 2", "")
            if s_name == "FP3": return session_dates.get("Practice 3", "")
            if s_name == "Sprint Qualifying": return session_dates.get("Sprint Qualifying", session_dates.get("Sprint Shootout", ""))
            return session_dates.get(s_name, "")

        def sort_key(s_name):
            ds = get_session_date(s_name)
            if not ds:
                fallback = {"FP1": 0, "FP2": 1, "FP3": 2, "Sprint Qualifying": 3, "Sprint": 4, "Qualifying": 5, "Race": 6}
                return fallback.get(s_name, 99)
            if "Z" in ds:
                ds = ds.replace("Z", "+00:00")
            try:
                return datetime.fromisoformat(ds).timestamp()
            except Exception:
                fallback = {"FP1": 0, "FP2": 1, "FP3": 2, "Sprint Qualifying": 3, "Sprint": 4, "Qualifying": 5, "Race": 6}
                return fallback.get(s_name, 99)

        sessions.sort(key=sort_key)

        # clear existing session widgets
        for i in reversed(range(self.session_list_layout.count())):
            w = self.session_list_layout.itemAt(i).widget()
            if w:
                w.setParent(None)

        now = datetime.now(timezone.utc)
        session_dates = ev.get("session_dates", {})

        available_sessions = []
        for s in sessions:
            session_date_str = get_session_date(s)
            if session_date_str:
                try:
                    session_dt = datetime.fromisoformat(session_date_str)
                    if session_dt <= now:
                        available_sessions.append(s)
                except Exception:
                    available_sessions.append(s)
            else:
                available_sessions.append(s)

        if not available_sessions:
            label = QLabel("No sessions available")
            label.setObjectName("empty-state")
            label.setAlignment(Qt.AlignCenter)
            self.session_list_layout.addWidget(label)
        else:
            for s in sessions:
                if s in available_sessions:
                    btn = QPushButton(s)
                    btn.setObjectName("session-button")
                    btn.setCursor(Qt.PointingHandCursor)
                    btn.clicked.connect(
                        lambda _, sname=s, e=ev: self._on_session_button_clicked(e, sname)
                    )
                    self.session_list_layout.addWidget(btn)

    def _on_session_button_clicked(self, ev, session_label):
        """Launch main.py in a separate process to run the selected session.

        Uses the same CLI flags that `main.py` understands: `--qualifying`,
        `--sprint-qualifying`, `--sprint`. Runs the command detached so the
        Qt UI remains responsive.
        """
        if not prompt_sign_in(self):
            return

        try:
            year = ev.get("year") or self.selected_year
        except Exception:
            year = None

        try:
            round_no = int(ev.get("round_number"))
        except Exception:
            round_no = None

        # map button labels to CLI flags
        flag = None
        if session_label == "Qualifying":
            flag = "--qualifying"
        elif session_label == "Sprint Qualifying":
            flag = "--sprint-qualifying"
        elif session_label == "Sprint":
            flag = "--sprint"
        elif session_label in ["FP1", "FP2", "FP3"]:
            flag = f"--{session_label.lower()}"

        main_path = os.path.normpath(
            os.path.join(os.path.dirname(__file__), "..", "..", "main.py")
        )
        cmd = [sys.executable, main_path, "--viewer"]
        if year is not None:
            cmd += ["--year", str(year)]
        if round_no is not None:
            cmd += ["--round", str(round_no)]
        if flag:
            cmd.append(flag)
        if "--verbose" in sys.argv:
            cmd.append("--verbose")
        # Show a modal loading dialog and load the session in a background thread.
        dlg = QProgressDialog("Loading session data...", None, 0, 0, self)
        dlg.setWindowTitle("Loading")
        dlg.setWindowModality(Qt.ApplicationModal)
        dlg.setCancelButton(None)
        dlg.setMinimumDuration(0)
        dlg.setRange(0, 0)
        dlg.show()
        QApplication.processEvents()

        # Map label -> fastf1 session type code
        session_code = 'R'
        if session_label == "Qualifying":
            session_code = 'Q'
        elif session_label == "Sprint Qualifying":
            session_code = 'SQ'
        elif session_label == "Sprint":
            session_code = 'S'
        elif session_label in ["FP1", "FP2", "FP3"]:
            session_code = session_label

        class FetchSessionWorker(QThread):
            result = Signal(object)
            error = Signal(str)

            def __init__(self, year, round_no, session_type, parent=None):
                super().__init__(parent)
                self.year = year
                self.round_no = round_no
                self.session_type = session_type

            def run(self):
                try:
                    try:
                        from src.f1_data import enable_cache
                        enable_cache()
                    except Exception:
                        pass
                    sess = load_session(self.year, self.round_no, self.session_type)
                    self.result.emit(sess)
                except Exception as e:
                    self.error.emit(str(e))

        def _on_loaded(session_obj):
            ready_path = os.path.join(tempfile.gettempdir(), f"f1_ready_{uuid.uuid4().hex}")
            cmd_with_ready = list(cmd) + ["--ready-file", ready_path]

            try:
                proc = subprocess.Popen(cmd_with_ready)
            except Exception as exc:
                try:
                    dlg.close()
                except Exception:
                    pass
                QMessageBox.critical(self, "Playback error", f"Failed to start playback:\n{exc}")
                return

            timer = QTimer(self)

            def _check_ready():
                try:
                    if os.path.exists(ready_path):
                        try:
                            dlg.close()
                        except Exception:
                            pass
                        timer.stop()
                        try:
                            os.remove(ready_path)
                        except Exception:
                            pass
                        return
                    if proc.poll() is not None:
                        try:
                            dlg.close()
                        except Exception:
                            pass
                        timer.stop()
                        QMessageBox.critical(self, "Playback error", "Playback process exited before signaling readiness")
                except Exception:
                    pass

            timer.timeout.connect(_check_ready)
            timer.start(200)
            self._play_proc = proc
            self._ready_timer = timer

        def _on_error(msg):
            try:
                dlg.close()
            except Exception:
                pass
            QMessageBox.critical(self, "Load error", f"Failed to load session data:\n{msg}")

        worker = FetchSessionWorker(year, round_no, session_code)
        worker.result.connect(_on_loaded)
        worker.error.connect(_on_error)
        self._session_worker = worker
        worker.start()

    def show_error(self, message):
        QMessageBox.critical(self, "Error", f"Failed to load schedule: {message}")
        self.loading_session = False

    def open_f1tv_login(self):
        F1TVLoginDialog(self).exec()

    def open_settings(self):
        dialog = SettingsDialog(self)
        dialog.exec()