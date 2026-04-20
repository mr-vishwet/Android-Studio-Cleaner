import sys
import os
import shutil
import psutil
import threading
import time
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QLabel,
    QMessageBox
)
from PyQt5.QtCore import Qt, QTimer


TARGET_PROCESSES = [
    "studio64.exe", "studio.exe", "java.exe", "gradle.exe", "gradlew.exe",
    "dart.exe", "adb.exe", "conhost.exe", "node.exe"
]


def delete_folder(path, details):
    try:
        if os.path.exists(path):
            shutil.rmtree(path, ignore_errors=True)
            details.append(f"Deleted folder: {path}")
        else:
            details.append(f"Folder not found: {path}")
    except:
        details.append(f"Failed to delete: {path}")


class CleanerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Android Studio Cache Cleaner")
        self.resize(420, 230)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        self.label = QLabel("Click the button to clean Android Studio cache")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.btn = QPushButton("Clean Now")
        self.btn.clicked.connect(self.start_cleaning)
        layout.addWidget(self.btn)

        self.details_btn = QPushButton("View Details")
        self.details_btn.setEnabled(False)
        self.details_btn.clicked.connect(self.show_details)
        layout.addWidget(self.details_btn)

        self.setLayout(layout)

        # Loading animation timer
        self.loading_timer = QTimer()
        self.loading_timer.timeout.connect(self.update_loading_text)
        self.loading_dots = 0

        # Store details here
        self.clean_details = []

    def update_loading_text(self):
        dots = "." * (self.loading_dots % 4)
        self.label.setText(f"Cleaning Please Wait{dots}")
        self.loading_dots += 1

    def start_cleaning(self):
        # Reset details
        self.clean_details = []

        # Disable buttons
        self.btn.setEnabled(False)
        self.details_btn.setEnabled(False)

        # Start loading animation
        self.loading_dots = 0
        self.loading_timer.start(300)

        # Run cleaning thread
        thread = threading.Thread(target=self.clean_system)
        thread.start()

    def clean_system(self):
        # ---- Kill processes ----
        killed_any = False
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                name = proc.info['name']
                if name in TARGET_PROCESSES:
                    proc.kill()
                    self.clean_details.append(f"Killed process: {name}")
                    killed_any = True
            except:
                pass

        if not killed_any:
            self.clean_details.append("No matching background processes found.")

        # ---- Gradle Cache ----
        gradle_path = os.path.join(os.path.expanduser("~"), ".gradle")
        delete_folder(os.path.join(gradle_path, "daemon"), self.clean_details)
        delete_folder(os.path.join(gradle_path, "caches"), self.clean_details)

        # ---- Android Studio Logs ----
        studio_log_base = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Google")
        if os.path.exists(studio_log_base):
            for folder in os.listdir(studio_log_base):
                if folder.startswith("AndroidStudio"):
                    delete_folder(os.path.join(studio_log_base, folder, "log"), self.clean_details)
        else:
            self.clean_details.append("Android Studio log directory not found.")

        # ---- Pub Cache ----
        pub_cache_path = os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "Pub", "Cache")
        delete_folder(pub_cache_path, self.clean_details)

        # ---- Project .dart_tool ----
        dart_tool = os.path.join(os.getcwd(), ".dart_tool")
        delete_folder(dart_tool, self.clean_details)

        # Smooth animation delay
        time.sleep(1)

        # Stop animation + update UI
        self.loading_timer.stop()
        self.label.setText("Cleanup Completed ✔")

        self.btn.setEnabled(True)
        self.details_btn.setEnabled(True)

    def show_details(self):
        details_text = "\n".join(self.clean_details)

        msg = QMessageBox(self)
        msg.setWindowTitle("Cleanup Details")
        msg.setText("Items cleaned:")
        msg.setDetailedText(details_text)
        msg.setIcon(QMessageBox.Information)
        msg.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CleanerApp()
    window.show()
    sys.exit(app.exec_())
