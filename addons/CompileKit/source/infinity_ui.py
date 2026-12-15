from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QMessageBox, QFileDialog, QInputDialog, QLineEdit
from infinity import health_summary, recovery_drill
from genesis_ui import GenesisDialog
from quantum_ui import QuantumDialog
from sentinel_ui import SentinelDialog
from titan_ui import TitanDialog


class InfinityDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w = window
        self.setWindowTitle('Infinity Control Center')
        layout = QVBoxLayout(self)
        for name, fn in [('Database health and data inventory', self.health),
                         ('Test encrypted backup without restoring', self.drill),
                         ('Backup, recovery and signed releases', lambda: GenesisDialog(window).exec()),
                         ('Productivity and collections', lambda: QuantumDialog(window).exec()),
                         ('Privacy and release reminders', lambda: SentinelDialog(window).exec()),
                         ('Mail and gaming performance', lambda: TitanDialog(window).exec()),
                         ('Theme Studio', window.theme_dialog), ('Close', self.reject)]:
            button = QPushButton(name)
            button.clicked.connect(fn)
            layout.addWidget(button)

    def info(self, title, message):
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(message)
        box.exec()

    def health(self):
        import sqlite3
        try:
            report = health_summary(self.w.foundation.db)
            self.info('Database health (all local workspaces)', '\n'.join(f'{k}: {v}' for k, v in report.items()))
        except sqlite3.Error:
            self.info('Database health', 'Database check failed. Keep existing backups and investigate before recovery.')

    def drill(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Select trusted encrypted backup', '', 'Genesis backup (*.rrg)')
        if not path:
            return
        password, ok = QInputDialog.getText(self, 'Backup passphrase', 'Passphrase (not saved)', QLineEdit.EchoMode.Password)
        if not ok:
            return
        try:
            size = recovery_drill(path, password)
            self.info('Recovery drill', f'Authenticated backup and database checks passed ({size} bytes). No plaintext file written; live database unchanged.')
        except (ValueError, OSError, RuntimeError) as exc:
            self.info('Recovery drill failed', str(exc))
