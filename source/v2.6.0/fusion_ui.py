"""Native dialogs for local workspace tools."""
import sqlite3
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QPushButton,QListWidget,QInputDialog,QMessageBox,QLabel,QLineEdit,QPlainTextEdit,QFormLayout)
from fusion import DIRECTORY,SEARCH,web_url

class FusionDialog(QDialog):
    def __init__(self,window):
        super().__init__(window); self.w=window; self.f=window.fusion; self.profile=window.workspace
        self.setWindowTitle('Fusion Center — Local workspace'); self.resize(760,480)
        layout=QVBoxLayout(self); layout.addWidget(QLabel('Local data only. Profiles are not authenticated security boundaries.'))
        for label,fn in [('Gaming library',lambda:self.library('Gaming')),('Anime watchlist',lambda:self.library('Anime')),('Mail drafts (local, unsent)',self.drafts),('Browser sessions',self.sessions),('Search provider',self.search)]:
            b=QPushButton(label); b.clicked.connect(fn); layout.addWidget(b)
        layout.addStretch()
    def error(self,exc): QMessageBox.warning(self,'Fusion Center',str(exc))
    def list_dialog(self,title):
        d=QDialog(self); d.setWindowTitle(title); d.resize(720,420); layout=QVBoxLayout(d); items=QListWidget(); layout.addWidget(items); buttons=QHBoxLayout(); layout.addLayout(buttons)
        def button(name,fn):
            b=QPushButton(name); b.clicked.connect(fn); buttons.addWidget(b)
        return d,items,button
    def library(self,kind):
        d,items,button=self.list_dialog(kind+' — personal collection'); rows=[]
        def refresh():
            rows[:]=self.f.library(self.profile,kind); items.clear()
            for _,title,url,status in rows: items.addItem(f'{status} | {title} | {url}')
        def add():
            title,ok=QInputDialog.getText(d,'Title','Game or anime title')
            if not ok:return
            url,ok=QInputDialog.getText(d,'Website','HTTP(S) address')
            if not ok:return
            status,ok=QInputDialog.getItem(d,'Status','Progress',['Planned','Active','Completed'],0,False)
            if ok:
                try:self.f.add(self.profile,kind,title,url,status); refresh()
                except (ValueError,sqlite3.Error) as exc:self.error(exc)
        def open_item():
            if items.currentRow()>=0:self.w.add_tab(rows[items.currentRow()][2]); d.accept(); self.accept()
        def remove():
            if items.currentRow()>=0:self.f.remove(self.profile,rows[items.currentRow()][0]); refresh()
        button('Add',add); button('Open',open_item); button('Remove',remove); refresh(); d.exec()
    def drafts(self):
        d,items,button=self.list_dialog('Local drafts — not sent or encrypted'); rows=[]
        def refresh():
            rows[:]=self.f.drafts(self.profile); items.clear()
            for _,recipient,subject,_ in rows:items.addItem(f'{subject or "(No subject)"} — {recipient}')
        def edit(existing=False):
            row=rows[items.currentRow()] if existing and items.currentRow()>=0 else None
            if existing and row is None:return
            editor=QDialog(d); editor.setWindowTitle('Local draft'); editor.resize(620,420); form=QFormLayout(editor)
            recipient=QLineEdit(row[1] if row else ''); subject=QLineEdit(row[2] if row else ''); body=QPlainTextEdit(row[3] if row else '')
            form.addRow('To',recipient); form.addRow('Subject',subject); form.addRow('Body',body); save=QPushButton('Save locally'); form.addRow(save)
            def store():
                try:self.f.draft(self.profile,recipient.text(),subject.text(),body.toPlainText(),row[0] if row else None); editor.accept(); refresh()
                except (ValueError,sqlite3.Error) as exc:self.error(exc)
            save.clicked.connect(store); editor.exec()
        def remove():
            if items.currentRow()>=0 and QMessageBox.question(d,'Delete draft','Delete selected local draft?')==QMessageBox.StandardButton.Yes:self.f.delete_draft(self.profile,rows[items.currentRow()][0]); refresh()
        button('New',lambda:edit()); button('Edit',lambda:edit(True)); button('Delete',remove); refresh(); d.exec()
    def sessions(self):
        d,items,button=self.list_dialog('Saved regular browsing sessions'); rows=[]
        def refresh():
            rows[:]=self.f.sessions(self.profile); items.clear()
            for name,urls in rows:items.addItem(f'{name} — {len(urls)} tabs')
        def save():
            urls=[]
            for i in range(self.w.tabs.count()):
                v=self.w.tabs.widget(i)
                if v.private_mode or v.mail_mode:continue
                try:urls.append(web_url(v.url().toString()))
                except ValueError:continue
            name,ok=QInputDialog.getText(d,'Session','Name (same name replaces existing session)')
            if ok:
                try:self.f.save_session(self.profile,name,urls); refresh()
                except (ValueError,sqlite3.Error) as exc:self.error(exc)
        def restore():
            if items.currentRow()<0:return
            for url in rows[items.currentRow()][1]:self.w.add_tab(url)
            d.accept(); self.accept()
        def remove():
            if items.currentRow()>=0:self.f.delete_session(self.profile,rows[items.currentRow()][0]); refresh()
        button('Save current tabs',save); button('Open session',restore); button('Delete',remove); refresh(); d.exec()
    def search(self):
        current=self.w.foundation.get(self.profile,'search','DuckDuckGo'); names=list(SEARCH)
        name,ok=QInputDialog.getItem(self,'Search','Search provider',names,names.index(current) if current in names else 0,False)
        if ok:self.w.foundation.set(self.profile,'search',name)
