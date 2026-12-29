from PyQt5 import QtWidgets, QtGui, QtCore
import sys
import os

class AdminPanel(QtWidgets.QTabWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Panel - Face Recognition System")
        self.setGeometry(200, 200, 800, 600)
        self.setStyleSheet("font-family: Arial; font-size: 12px; background-color: #f4f4f9;")
        self.initUI()

    def initUI(self):
        # Tabs
        self.known_tab = QtWidgets.QWidget()
        self.suspicious_tab = QtWidgets.QWidget()

        self.addTab(self.known_tab, "Known People")
        self.addTab(self.suspicious_tab, "Suspicious Photos")

        self.setup_known_tab()
        self.setup_suspicious_tab()

    def setup_known_tab(self):
        layout = QtWidgets.QVBoxLayout()

        self.known_list = QtWidgets.QListWidget()
        self.known_list.setStyleSheet("background-color: #ffffff; border: 1px solid #ddd;")
        self.load_known_people()

        add_button = QtWidgets.QPushButton("➕ Add Known Person")
        delete_button = QtWidgets.QPushButton("❌ Delete Selected")

        add_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 5px 10px;")
        delete_button.setStyleSheet("background-color: #f44336; color: white; padding: 5px 10px;")

        add_button.clicked.connect(self.add_known_person)
        delete_button.clicked.connect(self.delete_selected_known)

        layout.addWidget(self.known_list)
        layout.addWidget(add_button)
        layout.addWidget(delete_button)

        self.known_tab.setLayout(layout)

    def setup_suspicious_tab(self):
        layout = QtWidgets.QVBoxLayout()

        self.suspicious_list = QtWidgets.QListWidget()
        self.suspicious_list.setStyleSheet("background-color: #ffffff; border: 1px solid #ddd;")
        self.load_suspicious_photos()

        view_button = QtWidgets.QPushButton("🔍 View Selected Photo")
        view_button.setStyleSheet("background-color: #2196F3; color: white; padding: 5px 10px;")
        view_button.clicked.connect(self.view_suspicious_photo)

        layout.addWidget(self.suspicious_list)
        layout.addWidget(view_button)

        self.suspicious_tab.setLayout(layout)

    def load_known_people(self):
        self.known_list.clear()
        if os.path.exists("embeddings"):
            for name in os.listdir("embeddings"):
                self.known_list.addItem(name)

    def add_known_person(self):
        name, ok = QtWidgets.QInputDialog.getText(self, "Add Known Person", "Enter name:")
        if ok and name:
            os.makedirs(os.path.join("embeddings", name), exist_ok=True)
            self.load_known_people()

    def delete_selected_known(self):
        selected = self.known_list.currentItem()
        if selected:
            reply = QtWidgets.QMessageBox.question(self, "Confirm Delete", f"Are you sure you want to delete {selected.text()}?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
            if reply == QtWidgets.QMessageBox.Yes:
                name = selected.text()
                path = os.path.join("embeddings", name)
                if os.path.exists(path):
                    for file in os.listdir(path):
                        os.remove(os.path.join(path, file))
                    os.rmdir(path)
                self.load_known_people()

    def load_suspicious_photos(self):
        self.suspicious_list.clear()
        if os.path.exists("Suspicious"):
            for photo in os.listdir("Suspicious"):
                self.suspicious_list.addItem(photo)

    def view_suspicious_photo(self):
        selected = self.suspicious_list.currentItem()
        if selected:
            photo_path = os.path.join("Suspicious", selected.text())
            viewer = QtWidgets.QDialog(self)
            viewer.setWindowTitle("Suspicious Photo Viewer")
            layout = QtWidgets.QVBoxLayout()
            label = QtWidgets.QLabel()
            pixmap = QtGui.QPixmap(photo_path)
            label.setPixmap(pixmap.scaled(600, 400, QtCore.Qt.KeepAspectRatio))
            layout.addWidget(label)
            viewer.setLayout(layout)
            viewer.exec_()

app = QtWidgets.QApplication(sys.argv)
window = AdminPanel()
window.show()
sys.exit(app.exec_())
