
from PyQt5.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget, QComboBox, QPushButton, QProgressBar
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from core import get_usb_drives, create_bootable_usb

class Worker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)

    def __init__(self, usb_drive, iso_path):
        super().__init__()
        self.usb_drive = usb_drive
        self.iso_path = iso_path

    def run(self):
        result = create_bootable_usb(self.usb_drive, self.iso_path, self.progress.emit)
        self.finished.emit(result)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('EraseProof USB Creator')
        self.setGeometry(100, 100, 400, 200)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.welcome_label = QLabel('Welcome to EraseProof!')
        self.layout.addWidget(self.welcome_label)

        self.usb_dropdown = QComboBox()
        self.usb_dropdown.currentIndexChanged.connect(self.on_usb_selected)
        self.layout.addWidget(self.usb_dropdown)

        self.warning_label = QLabel('Warning: All data on the selected USB drive will be permanently erased.')
        self.warning_label.setStyleSheet('color: red')
        self.layout.addWidget(self.warning_label)

        self.create_button = QPushButton('Create Bootable USB')
        self.create_button.setEnabled(False)
        self.create_button.clicked.connect(self.on_create_clicked)
        self.layout.addWidget(self.create_button)

        self.progress_bar = QProgressBar()
        self.layout.addWidget(self.progress_bar)

        self.status_label = QLabel('')
        self.layout.addWidget(self.status_label)

        self.populate_usb_drives()

    def populate_usb_drives(self):
        self.usb_dropdown.clear()
        drives = get_usb_drives()
        self.usb_dropdown.addItems(drives)

    def on_usb_selected(self, index):
        if index != -1:
            self.create_button.setEnabled(True)

    def on_create_clicked(self):
        usb_drive = self.usb_dropdown.currentText()
        # In a real app, we would have a way to select the ISO
        iso_path = 'resources/erase_proof.iso' 
        
        self.create_button.setEnabled(False)
        self.status_label.setText('Creating bootable USB...')

        self.worker = Worker(usb_drive, iso_path)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.finished.connect(self.on_creation_finished)
        self.worker.start()

    def on_creation_finished(self, result):
        self.status_label.setText(result)
        self.create_button.setEnabled(True)
        if result == "USB Ready":
            self.show_final_instructions()

    def show_final_instructions(self):
        self.welcome_label.setText("USB Ready!")
        self.usb_dropdown.hide()
        self.warning_label.hide()
        self.create_button.hide()
        self.progress_bar.hide()
        self.status_label.setText(
            "Please shut down your computer, insert the USB, and boot from it."
        )
