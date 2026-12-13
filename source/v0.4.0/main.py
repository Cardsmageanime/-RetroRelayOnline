"""Retro Relay Online 0.4.0 — shared Qt browser preview."""
import sys, os, json, subprocess
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QTimer
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QLineEdit,QTabWidget,QMessageBox,QListWidget,QDialog,QLabel,QFileDialog)
from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from core import Store,destination
from integration import Components, MAIL_URL
ROOT=Path(__file__).resolve().parent
HUBS={'Gaming':[('Steam','https://store.steampowered.com'),('GOG','https://www.gog.com'),('Epic','https://store.epicgames.com'),('Twitch','https://www.twitch.tv'),('Kick','https://kick.com')], 'Anime':[('AniList','https://anilist.co'),('MyAnimeList','https://myanimelist.net'),('Crunchyroll','https://www.crunchyroll.com'),('Toei Animation','https://www.toei-animation.com')], 'Mail':[]}
class Window(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('Retro Relay Online 0.4.0 | Preview'); self.resize(1250,800)
        self.components=Components(ROOT); self.mail_attempts=0
        self.store=Store(ROOT/'browser.sqlite'); self.private=QWebEngineProfile(self); self.private.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile=QWebEngineProfile('retro-relay-040',self); self.profile.setPersistentStoragePath(str(ROOT/'profile')); self.profile.setCachePath(str(ROOT/'cache'))
        for profile in (self.profile,self.private): profile.downloadRequested.connect(self.download)
        self.tabs=QTabWidget(); self.tabs.setTabsClosable(True); self.tabs.tabCloseRequested.connect(self.close_tab); self.tabs.currentChanged.connect(self.sync)
        self.address=QLineEdit(); self.address.setPlaceholderText('Search or enter website'); self.address.returnPressed.connect(self.navigate)
        panel=QWidget(); layout=QVBoxLayout(panel); nav=QHBoxLayout(); hubs=QHBoxLayout()
        def button(row,label,fn):
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        for label,fn in [('Back',lambda:self.view().back()),('Forward',lambda:self.view().forward()),('Reload',lambda:self.view().reload()),('Home',lambda:self.hub('Home')),('+ Tab',lambda:self.add_tab()),('Private',lambda:self.add_tab(private=True))]: button(nav,label,fn)
        nav.addWidget(self.address,1); button(nav,'Go',self.navigate); button(nav,'Bookmark',self.bookmark)
        for name in ['Home','Gaming','Anime','Mail']: button(hubs,name,lambda checked=False,n=name:self.hub(n))
        button(hubs,'Bookmarks',lambda:self.show_list('bookmarks')); button(hubs,'History',lambda:self.show_list('history')); button(hubs,'Original Gaming',lambda:self.launch_component('gaming')); button(hubs,'Original Anime',lambda:self.launch_component('anime')); button(hubs,'Open Mail',self.open_mail); button(hubs,'Diagnostics',lambda:QMessageBox.information(self,'Components',self.components.status()))
        layout.addLayout(nav); layout.addLayout(hubs); layout.addWidget(self.tabs,1); self.setCentralWidget(panel)
        self.setStyleSheet('QWidget{background:#101827;color:#e6efff;font:14px "Segoe UI"} QPushButton{background:#263b60;border:0;border-radius:6px;padding:9px} QPushButton:hover{background:#405e91} QLineEdit{background:#202c44;padding:9px;border:1px solid #50668a;border-radius:6px} QTabBar::tab{padding:10px;background:#26344c} QTabBar::tab:selected{background:#405e91}')
        self.add_tab(); self.hub('Home')
    def view(self): return self.tabs.currentWidget()
    def add_tab(self,url=None,private=False):
        view=QWebEngineView(); page=QWebEnginePage(self.private if private else self.profile,view); view.setPage(page); view.private_mode=private
        page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,False)
        self.tabs.addTab(view,'Private' if private else 'New tab'); self.tabs.setCurrentWidget(view)
        view.titleChanged.connect(lambda title,v=view:self.title_for(v,title)); view.urlChanged.connect(lambda _:self.sync()); view.loadFinished.connect(lambda ok,v=view:self.record(v,ok))
        if url: view.setUrl(QUrl(url))
        else: self.hub('Home')
    def title_for(self,v,title):
        i=self.tabs.indexOf(v)
        if i>=0:self.tabs.setTabText(i,('Private: ' if v.private_mode else '')+(title or 'New tab')[:35])
    def sync(self,*_):
        v=self.view()
        if v:self.address.setText(v.url().toString() if v.url().scheme() in ('http','https') else '')
    def navigate(self):
        try:
            url=destination(self.address.text())
            if url:self.view().setUrl(QUrl(url))
        except ValueError as exc: QMessageBox.warning(self,'Address',str(exc))
    def hub(self,name):
        v=self.view()
        if not v:return
        links=HUBS.get(name,[pair for pairs in HUBS.values() for pair in pairs]); cards=''.join(f'<a href="{url}">{title}</a>' for title,url in links)
        v.setHtml(f'''<!doctype html><meta charset="utf-8"><title>{name} Hub</title><style>body{{background:#101827;color:#e4efff;font:20px sans-serif;padding:7%}} h1{{font-size:48px}} a{{display:inline-block;background:#263b60;color:white;padding:20px;margin:8px;border-radius:12px;text-decoration:none}} p{{color:#a3b9dc}}</style><h1>Retro Relay / {name}</h1><p>Gaming · Anime · Communication</p><p>Use Open Mail to start the isolated local mail preview.</p>{cards}''')
    def record(self,v,ok):
        if ok and not v.private_mode and v.url().scheme() in ('http','https'): self.store.visit(v.url().toString(),v.title())
    def bookmark(self):
        v=self.view()
        if not v.private_mode and v.url().scheme() in ('http','https'): self.store.bookmark(v.url().toString(),v.title()); self.statusBar().showMessage('Bookmark saved',3000)
    def show_list(self,kind):
        d=QDialog(self); d.setWindowTitle(kind.title()); d.resize(700,400); l=QVBoxLayout(d); items=QListWidget(); rows=self.store.entries(kind)
        for title,url in rows: items.addItem(f'{title} — {url}')
        l.addWidget(items); items.itemDoubleClicked.connect(lambda item:(self.add_tab(rows[items.row(item)][1]),d.accept()))
        if kind=='history':
            b=QPushButton('Clear local history'); l.addWidget(b); b.clicked.connect(lambda:(self.store.clear_history(),d.accept()))
        d.exec()
    def download(self,request):
        path,_=QFileDialog.getSaveFileName(self,'Save download',str(Path.home()/'Downloads'/request.downloadFileName()))
        if path: request.setDownloadDirectory(str(Path(path).parent)); request.setDownloadFileName(Path(path).name); request.accept()
        else: request.cancel()
    def close_tab(self,i):
        if self.tabs.count()==1:self.add_tab()
        v=self.tabs.widget(i); self.tabs.removeTab(i); v.deleteLater()
    def launch_component(self,name):
        try:
            self.components.start(name)
            self.statusBar().showMessage(name + ' launch requested',3000)
        except (OSError,ValueError,RuntimeError) as exc:
            QMessageBox.warning(self,'Component launch',str(exc))
    def open_mail(self):
        try:
            self.components.start('mail')
        except (OSError,ValueError,RuntimeError) as exc:
            QMessageBox.warning(self,'Mail',str(exc)); return
        self.mail_attempts=0
        self.poll_mail()
    def poll_mail(self):
        if self.components.mail_ready():
            self.add_tab(MAIL_URL,private=True); return
        self.mail_attempts+=1
        if self.mail_attempts>=30 or not self.components.running('mail'):
            QMessageBox.warning(self,'Mail','Mail did not become ready. Inspect mail.log in the installation folder.'); return
        QTimer.singleShot(500,self.poll_mail)
    def closeEvent(self,event):
        self.components.stop_mail(); self.store.close(); super().closeEvent(event)
if __name__=='__main__':
    app=QApplication(sys.argv); w=Window(); w.show(); sys.exit(app.exec())
