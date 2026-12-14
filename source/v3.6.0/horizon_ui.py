"""Native Horizon center; no remote requests until a user opens a search."""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QPushButton, QInputDialog,
                              QMessageBox, QFileDialog, QLineEdit, QLabel)
from horizon import DISCOVERY, FITS, discovery_url, export_message, update_progress, workspace_counts


class HorizonDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w = window
        self.setWindowTitle('Horizon Center')
        self.resize(480, 340)
        layout = QVBoxLayout(self)
        counts = workspace_counts(window.foundation.db, window.workspace)
        layout.addWidget(QLabel('Local workspace: ' + ', '.join(f'{k.split("_", 1)[1]}: {v}' for k,v in counts.items())))
        for label, method in [('Search gaming / anime platforms', self.discovery),
                              ('Update collection progress', self.progress),
                              ('Wallpaper fit', self.fit),
                              ('Export unsent draft (.eml)', self.export_draft),
                              ('Find text in page', self.find_page)]:
            button = QPushButton(label)
            button.clicked.connect(method)
            layout.addWidget(button)
        close = QPushButton('Close')
        close.clicked.connect(self.accept)
        layout.addWidget(close)

    def discovery(self):
        platform, ok = QInputDialog.getItem(self, 'Discovery', 'Platform', list(DISCOVERY), 0, False)
        if not ok: return
        query, ok = QInputDialog.getText(self, 'Discovery', 'Search title')
        if ok:
            try: self.w.add_tab(discovery_url(platform, query))
            except ValueError as exc: QMessageBox.warning(self, 'Discovery', str(exc))

    def progress(self):
        kind, ok = QInputDialog.getItem(self, 'Collection', 'Type', ['Gaming', 'Anime'], 0, False)
        if not ok: return
        rows = self.w.fusion.library(self.w.workspace, kind)
        if not rows: return QMessageBox.information(self, 'Collection', 'Add a title in Fusion first.')
        choices = [f'{i+1}. {r[1]} ({r[3]})' for i,r in enumerate(rows)]
        item, ok = QInputDialog.getItem(self, 'Collection', 'Title', choices, 0, False)
        if not ok: return
        status, ok = QInputDialog.getItem(self, 'Progress', 'New status', ['Planned','Active','Completed'], 0, False)
        if ok:
            try: update_progress(self.w.foundation.db, self.w.workspace, rows[choices.index(item)][0], status)
            except ValueError as exc: QMessageBox.warning(self, 'Collection', str(exc))

    def fit(self):
        fit, ok = QInputDialog.getItem(self, 'Wallpaper', 'Fit mode', list(FITS), 0, False)
        if ok:
            self.w.foundation.set(self.w.workspace, 'wallpaper_fit', fit)
            self.w.add_tab()

    def export_draft(self):
        rows = self.w.fusion.drafts(self.w.workspace)
        if not rows: return QMessageBox.information(self, 'Drafts', 'Create a local draft in Fusion first.')
        choices = [f'{i+1}. {r[2] or "Untitled"}' for i,r in enumerate(rows)]
        selected, ok = QInputDialog.getItem(self, 'Drafts', 'Select unsent draft', choices, 0, False)
        if not ok: return
        if QMessageBox.question(self, 'Plaintext export', 'Export a plaintext message file? This does not send email.') != QMessageBox.StandardButton.Yes: return
        path, _ = QFileDialog.getSaveFileName(self, 'Export draft', 'draft.eml', 'Email message (*.eml)')
        if path:
            try: export_message(path, *rows[choices.index(selected)][1:])
            except (ValueError, OSError) as exc: QMessageBox.warning(self, 'Export', str(exc))
            else: QMessageBox.information(self, 'Export', 'Unsent message exported.')

    def find_page(self):
        self.accept()
        self.w.find_page()
