"""Native Nexus Center; local tools only, no account login or transmission."""
import sqlite3
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QPushButton,QListWidget,
    QInputDialog,QMessageBox,QFileDialog,QLineEdit,QCheckBox,QLabel)
from nexus import export_file

class NexusDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w=window; self.n=window.nexus; self.profile=window.workspace
        self.setWindowTitle('Nexus Center 2.6'); self.resize(600,340)
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel('Local organization • encrypted files • download activity'))
        for label,fn in [('Gaming collections',lambda:self.library('Gaming')),('Anime collections',lambda:self.library('Anime')),
                         ('Free Theme Studio',self.w.theme_dialog),('Mail server settings (no login)',self.accounts),
                         ('Encrypted file vault',self.vault),('Regular download activity',self.downloads)]:
            b=QPushButton(label); b.clicked.connect(fn); layout.addWidget(b)
    def panel(self,title):
        d=QDialog(self); d.setWindowTitle(title); d.resize(740,440)
        layout=QVBoxLayout(d); items=QListWidget(); layout.addWidget(items)
        bar=QHBoxLayout(); layout.addLayout(bar)
        def button(label,fn):
            b=QPushButton(label); b.clicked.connect(fn); bar.addWidget(b)
        return d,layout,items,button
    def error(self,exc):
        QMessageBox.warning(self,'Nexus',str(exc))
    def library(self,kind):
        d,layout,items,button=self.panel(kind+' filters and favorites'); rows=[]
        query=QLineEdit(); query.setPlaceholderText('Search title, category or status'); layout.insertWidget(0,query)
        fav=QCheckBox('Favorites only'); layout.insertWidget(1,fav)
        def refresh(*_):
            rows[:]=self.n.library(self.profile,kind,query.text()[:160],fav.isChecked()); items.clear()
            for _,title,url,status,category,star in rows:
                items.addItem(('★ ' if star else '')+f'{title} | {status} | {category}')
        def tag():
            if items.currentRow()<0:return
            r=rows[items.currentRow()]; category,ok=QInputDialog.getText(d,'Category','Category',text=r[4])
            if not ok:return
            star=QMessageBox.question(d,'Favorite','Mark as favorite?')==QMessageBox.StandardButton.Yes
            try:self.n.tag(self.profile,r[0],category,star); refresh()
            except (ValueError,sqlite3.Error) as exc:self.error(exc)
        def open_item():
            if items.currentRow()>=0:self.w.add_tab(rows[items.currentRow()][2]); d.accept(); self.accept()
        query.textChanged.connect(refresh); fav.toggled.connect(refresh)
        button('Set category / favorite',tag); button('Open',open_item); refresh(); d.exec()
    def accounts(self):
        d,layout,items,button=self.panel('Mail configuration — no credentials or network connection'); rows=[]
        def refresh():
            rows[:]=self.n.accounts(self.profile); items.clear()
            for _,email,imap,smtp in rows:items.addItem(f'{email} | IMAP: {imap} | SMTP: {smtp}')
        def add():
            values=[]
            for label in ('Email address','IMAP hostname','SMTP hostname'):
                value,ok=QInputDialog.getText(d,'Mail configuration',label)
                if not ok:return
                values.append(value)
            try:self.n.account(self.profile,*values); refresh()
            except (ValueError,sqlite3.Error) as exc:self.error(exc)
        def remove():
            if items.currentRow()>=0:self.n.remove_account(self.profile,rows[items.currentRow()][0]); refresh()
        button('Add settings',add); button('Remove',remove); refresh(); d.exec()
    def vault(self):
        d,layout,items,button=self.panel('Encrypted file vault — 5 MiB each, no sending'); rows=[]
        layout.insertWidget(0,QLabel('Keep your passphrase. Exported files are plaintext; originals are unchanged.'))
        def refresh():
            rows[:]=self.n.files(self.profile); items.clear(); items.addItems(rows)
        def password():return QInputDialog.getText(d,'Vault passphrase','At least 12 characters',QLineEdit.EchoMode.Password)
        def add():
            path,_=QFileDialog.getOpenFileName(d,'Choose file to encrypt')
            if not path:return
            pw,ok=password()
            if not ok:return
            confirm,ok=password()
            if not ok:return
            if pw!=confirm:self.error('Passphrases do not match'); return
            try:self.n.import_file(self.profile,path,pw); refresh()
            except (ValueError,OSError,sqlite3.Error) as exc:self.error(exc)
        def extract():
            if items.currentRow()<0:return
            pw,ok=password()
            if not ok:return
            try:
                name,data=self.n.read_file(self.profile,rows[items.currentRow()],pw)
                # Do not use an untrusted decrypted filename as an output path.
                path,_=QFileDialog.getSaveFileName(d,'Export plaintext file: '+name,'')
                if path:export_file(path,data)
            except (ValueError,OSError,sqlite3.Error) as exc:self.error(exc)
        def remove():
            if items.currentRow()>=0 and QMessageBox.question(d,'Delete','Delete encrypted copy?')==QMessageBox.StandardButton.Yes:
                self.n.remove_file(self.profile,rows[items.currentRow()]); refresh()
        button('Encrypt file',add); button('Export',extract); button('Delete',remove); refresh(); d.exec()
    def downloads(self):
        d,layout,items,button=self.panel('Regular downloads — current application session')
        def refresh():
            items.clear()
            for entry in self.w.download_log:
                if entry['profile']==self.profile:items.addItem(f"{entry['name']} | {entry['state']} | {entry['received']} bytes")
        button('Refresh',refresh); refresh(); d.exec()
