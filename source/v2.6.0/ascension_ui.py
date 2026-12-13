"""Native Ascension tools. No mail transmission or background network requests."""
import json
import sqlite3
from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QLineEdit,QPlainTextEdit,QLabel
from ascension import storage_report
from fusion import web_url

class AscensionDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w=window; self.a=window.ascension; self.profile=window.workspace
        self.setWindowTitle('Ascension Center'); self.resize(480,350)
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel('Local release dates, encrypted notes and manual recovery.'))
        for title,action in [('Gaming release planner',lambda:self.planner('Gaming')),
                             ('Anime release planner',lambda:self.planner('Anime')),
                             ('Encrypted notes',self.notes),('Save recovery checkpoint',self.checkpoint),
                             ('Restore recovery checkpoint',self.restore),('Storage diagnostics',self.report)]:
            b=QPushButton(title); b.clicked.connect(action); layout.addWidget(b)
    def error(self, exc):
        QMessageBox.warning(self,'Ascension Center',str(exc))
    def planner(self,kind):
        action,ok=QInputDialog.getItem(self,kind,'Choose action',['Add date','Open or remove entry'],0,False)
        if not ok:return
        try:
            if action=='Add date':
                title,ok=QInputDialog.getText(self,kind,'Title')
                if not ok:return
                day,ok=QInputDialog.getText(self,kind,'Release date (YYYY-MM-DD; manually entered)')
                if not ok:return
                url,ok=QInputDialog.getText(self,kind,'Website address')
                if ok:self.a.schedule(self.profile,kind,title,day,url)
            else:
                rows=self.a.releases(self.profile,kind)
                labels=[f'{i+1}. {r[2]} | {r[1]}' for i,r in enumerate(rows)]
                if not labels:return
                selected,ok=QInputDialog.getItem(self,kind,'Entry',labels,0,False)
                if not ok:return
                row=rows[labels.index(selected)]
                action,ok=QInputDialog.getItem(self,kind,'Action',['Open website','Remove'],0,False)
                if ok and action=='Open website':self.w.add_tab(row[3]); self.accept()
                elif ok:self.a.remove_release(self.profile,row[0])
        except (ValueError,sqlite3.Error) as exc:self.error(exc)
    def notes(self):
        action,ok=QInputDialog.getItem(self,'Encrypted notes','Separate from older plaintext mail drafts. Lost passphrases cannot be recovered.',['Create','Read','Delete'],0,False)
        if not ok:return
        try:
            if action=='Create':
                text,ok=QInputDialog.getMultiLineText(self,'New encrypted note','Note or unsent draft')
                if not ok:return
                pw,ok=QInputDialog.getText(self,'Passphrase','At least 12 characters',QLineEdit.EchoMode.Password)
                if not ok:return
                confirm,ok=QInputDialog.getText(self,'Confirm','Repeat passphrase',QLineEdit.EchoMode.Password)
                if not ok:return
                if pw!=confirm:raise ValueError('Passphrases do not match')
                ident=self.a.save_note(self.profile,text,pw)
                QMessageBox.information(self,'Saved','Encrypted note '+ident)
            else:
                ids=self.a.notes(self.profile)
                if not ids:return
                ident,ok=QInputDialog.getItem(self,'Encrypted notes','Note ID',ids,0,False)
                if not ok:return
                if action=='Delete':
                    if QMessageBox.question(self,'Delete','Permanently remove this encrypted note?')==QMessageBox.StandardButton.Yes:self.a.delete_note(self.profile,ident)
                else:
                    pw,ok=QInputDialog.getText(self,'Unlock','Passphrase',QLineEdit.EchoMode.Password)
                    if not ok:return
                    d=QDialog(self); d.setWindowTitle('Decrypted note'); d.resize(600,420)
                    layout=QVBoxLayout(d); edit=QPlainTextEdit(self.a.read_note(self.profile,ident,pw)); edit.setReadOnly(True); layout.addWidget(edit); d.exec()
        except (ValueError,sqlite3.Error) as exc:self.error(exc)
    def checkpoint(self):
        urls=[]
        for i in range(self.w.tabs.count()):
            v=self.w.tabs.widget(i)
            if v.private_mode or v.mail_mode:continue
            try:urls.append(web_url(v.url().toString()))
            except ValueError:continue
        try:
            self.a.checkpoint(self.profile,urls)
            QMessageBox.information(self,'Recovery',f'Saved {len(urls)} regular tabs (unencrypted URLs).')
        except (ValueError,sqlite3.Error) as exc:self.error(exc)
    def restore(self):
        try:
            urls=self.a.recover(self.profile)
            if urls and QMessageBox.question(self,'Restore',f'Open {len(urls)} saved regular tabs?')==QMessageBox.StandardButton.Yes:
                for url in urls:self.w.add_tab(url)
                self.accept()
        except (ValueError,sqlite3.Error) as exc:self.error(exc)
    def report(self):
        try:QMessageBox.information(self,'Storage diagnostics',json.dumps(storage_report(self.w.foundation.path.parent),indent=2))
        except OSError as exc:self.error(exc)
