import sys
import os
import shutil
import psutil

from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout,
    QLabel, QTextEdit, QProgressBar, QComboBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QObject, QThread


# -------- Helpers --------

def safe_delete(path, emit):
    if os.path.exists(path):
        emit(f"Deleting: {path}")
        shutil.rmtree(path, ignore_errors=True)
        emit("✔ Deleted")
    else:
        emit("• Skipped (not found)")


def detect_running_projects():
    projects = set()

    for proc in psutil.process_iter(['name', 'cwd']):
        try:
            if proc.info['name'] in ("gradle.exe", "gradlew.exe", "dart.exe"):
                cwd = proc.info['cwd']
                if cwd and os.path.exists(cwd):
                    projects.add(cwd)
        except:
            pass

    return sorted(projects)


# -------- Signals --------

class CleanerSignals(QObject):
    log = pyqtSignal(str)
    progress = pyqtSignal(int)
    finished = pyqtSignal()


# -------- Worker --------

class CleanerWorker(QThread):
    def __init__(self, project_path, signals):
        super().__init__()
        self.project = project_path
        self.signals = signals

    def emit(self, msg):
        self.signals.log.emit(msg)
        self.msleep(120)

    def run(self):
        steps = [
            ".dart_tool",
            "build",
            ".flutter-plugins",
            ".flutter-plugins-dependencies",
            ".gradle"
        ]

        total = len(steps)
        completed = 0

        self.emit(f"Cleaning project: {self.project}")

        for folder in steps:
            path = os.path.join(self.project, folder)
            safe_delete(path, self.emit)

            completed += 1
            percent = int((completed / total) * 100)
            self.signals.progress.emit(percent)

        self.emit("Finalizing cleanup...")
        self.msleep(300)
        self.signals.progress.emit(100)
        self.signals.finished.emit()


# -------- UI --------

class CleanerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Android Studio Project Cleaner")
        self.setFixedSize(560, 380)

        layout = QVBoxLayout(self)

        title = QLabel("Android Studio – Project Cache Cleaner")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:18px;font-weight:600;")
        layout.addWidget(title)

        self.project_picker = QComboBox()
        self.refresh_projects()
        layout.addWidget(self.project_picker)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        layout.addWidget(self.progress)

        self.clean_btn = QPushButton("🧹 Clean Selected Project")
        self.clean_btn.setFixedHeight(40)
        self.clean_btn.clicked.connect(self.start_clean)
        layout.addWidget(self.clean_btn)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("font-family:Consolas;font-size:12px;")
        layout.addWidget(self.log)

    def refresh_projects(self):
        self.project_picker.clear()
        projects = detect_running_projects()
        if projects:
            self.project_picker.addItems(projects)
        else:
            self.project_picker.addItem("No running projects detected")

    def start_clean(self):
        project = self.project_picker.currentText()
        if not os.path.exists(project):
            self.log.append("❌ Invalid project selected")
            return

        self.clean_btn.setEnabled(False)
        self.log.clear()
        self.progress.setValue(0)

        self.signals = CleanerSignals()
        self.signals.log.connect(self.log.append)
        self.signals.progress.connect(self.progress.setValue)
        self.signals.finished.connect(self.finish_clean)

        self.worker = CleanerWorker(project, self.signals)
        self.worker.start()

    def finish_clean(self):
        self.log.append("✔ Cleanup completed")
        self.clean_btn.setEnabled(True)


# -------- Main --------

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CleanerApp()
    window.show()
    sys.exit(app.exec_())
