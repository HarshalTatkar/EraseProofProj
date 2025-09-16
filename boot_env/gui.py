
from PyQt5.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget, QComboBox, QPushButton, QProgressBar, QMessageBox
from PyQt5.QtCore import QThread, pyqtSignal
from wiper import get_drives, wipe_drive
from cert_generator import generate_certificates

class WipeWorker(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(str)

    def __init__(self, drive, drive_type):
        super().__init__()
        self.drive = drive
        self.drive_type = drive_type

    def run(self):
        result = wipe_drive(self.drive, self.drive_type, self.progress_callback)
        self.finished.emit(result)

    def progress_callback(self, p, status):
        self.progress.emit(p, status)

class WipingGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('EraseProof Secure Wipe')
        self.setGeometry(100, 100, 400, 200)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.drive_label = QLabel('Select drive to wipe:')
        self.layout.addWidget(self.drive_label)

        self.drive_dropdown = QComboBox()
        self.drive_dropdown.currentIndexChanged.connect(self.on_drive_selected)
        self.layout.addWidget(self.drive_dropdown)

        self.wipe_button = QPushButton('Wipe Drive')
        self.wipe_button.setEnabled(False)
        self.wipe_button.clicked.connect(self.on_wipe_clicked)
        self.layout.addWidget(self.wipe_button)

        self.progress_bar = QProgressBar()
        self.layout.addWidget(self.progress_bar)

        self.status_label = QLabel('')
        self.layout.addWidget(self.status_label)

        self.populate_drives()

    def populate_drives(self):
        self.drive_dropdown.clear()
        drives = get_drives()
        self.drive_dropdown.addItems([f"{d['name']} ({d['type']})" for d in drives])

    def on_drive_selected(self, index):
        if index != -1:
            self.wipe_button.setEnabled(True)

    def on_wipe_clicked(self):
        drive_text = self.drive_dropdown.currentText()
        drive_name = drive_text.split(" ")[0]
        drive_type = "SSD" if "SSD" in drive_text else "HDD"

        reply = QMessageBox.question(self, 'Confirm Wipe', 
            f"Are you sure you want to permanently wipe {drive_name}? This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            self.wipe_button.setEnabled(False)
            self.worker = WipeWorker(drive_name, drive_type)
            self.worker.progress.connect(self.update_progress)
            self.worker.finished.connect(self.on_wipe_finished)
            self.worker.start()

    def update_progress(self, p, status):
        self.progress_bar.setValue(p)
        self.status_label.setText(status)

    def on_wipe_finished(self, result):
        self.status_label.setText(result)
        if "successfully" in result.lower():
            drive_info = {"drive": self.drive_dropdown.currentText(), "status": "Wiped Successfully"}
            cert_paths = generate_certificates(drive_info, "/mnt/usb") # Assuming USB is mounted at /mnt/usb
            self.status_label.setText(f"Wipe complete. Certificates saved to {cert_paths}")
        self.wipe_button.setEnabled(True)
