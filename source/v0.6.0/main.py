"""Retro Relay Online 0.6.0 — shared Qt browser preview."""
import sys, os, json, subprocess, sqlite3
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QTimer, QCoreApplication, QEvent
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QLineEdit,QTabWidget,QMessageBox,QListWidget,QDialog,QLabel,QFileDialog,QInputDialog)
from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings,QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QDesktopServices
from diagnostics import hardware_report, PROFILES
from mail_policy import mail_allowed
from core import Store,destination
from foundation import Foundation
from integration import Components, MAIL_URL
ROOT=Path(__file__).resolve().parent
HUBS={'Gaming':[('Steam','https://store.steampowered.com'),('GOG','https://www.gog.com'),('Epic','https://store.epicgames.com'),('Twitch','https://www.twitch.tv'),('Kick','https://kick.com')], 'Anime':[('AniList','https://anilist.co'),('MyAnimeList','https://myanimelist.net'),('Crunchyroll','https://www.crunchyroll.com'),('Toei Animation','https://www.toei-animation.com')], 'Mail':[]}
class MailInterceptor(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        if not mail_allowed(info.requestUrl().toString()):
            info.block(True)

class MailPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, is_main):
        return mail_allowed(url.toString())

class Window(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('Retro Relay Online 0.6.0 | Preview'); self.resize(1250,800)
        self.components=Components(ROOT); self.mail_attempts=0; self.closing=False; self.mail_pending=False; self.performance="Balanced"
        self.foundation=Foundation(Path(os.environ.get('LOCALAPPDATA',str(Path.home()))) / 'RetroRelayOnline' / 'foundation.sqlite')
        self.workspace=self.foundation.active(); self.performance=self.foundation.get(self.workspace,'performance','Balanced')
        self.store=Store(ROOT/'browser.sqlite'); self.private=QWebEngineProfile(self); self.private.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile=QWebEngineProfile('retro-relay-060',self); self.profile.setPersistentStoragePath(str(ROOT/'profile')); self.profile.setCachePath(str(ROOT/'cache'))
        self.mail_profile=QWebEngineProfile(self); self.mail_filter=MailInterceptor(self.mail_profile); self.mail_profile.setUrlRequestInterceptor(self.mail_filter)
        for profile in (self.profile,self.private,self.mail_profile): profile.downloadRequested.connect(self.download)
        self.tabs=QTabWidget(); self.tabs.setTabsClosable(True); self.tabs.tabCloseRequested.connect(self.close_tab); self.tabs.currentChanged.connect(self.sync)
        self.address=QLineEdit(); self.address.setPlaceholderText('Search or enter website'); self.address.returnPressed.connect(self.navigate)
        panel=QWidget(); layout=QVBoxLayout(panel); nav=QHBoxLayout(); hubs=QHBoxLayout()
        def button(row,label,fn):
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        for label,fn in [('Back',lambda:self.view().back()),('Forward',lambda:self.view().forward()),('Reload',lambda:self.view().reload()),('Home',lambda:self.hub('Home')),('+ Tab',lambda:self.add_tab()),('Private',lambda:self.add_tab(private=True))]: button(nav,label,fn)
        nav.addWidget(self.address,1); button(nav,'Go',self.navigate); button(nav,'Bookmark',self.bookmark)
        for name in ['Home','Gaming','Anime','Mail']: button(hubs,name,lambda checked=False,n=name:self.hub(n))
        button(hubs,'Bookmarks',lambda:self.show_list('bookmarks')); button(hubs,'History',lambda:self.show_list('history')); button(hubs,'Original Gaming',lambda:self.launch_component('gaming')); button(hubs,'Original Anime',lambda:self.launch_component('anime')); button(hubs,'Open Mail',self.open_mail); button(hubs,'Diagnostics',self.diagnostics); button(hubs,'Performance',self.performance_dialog); button(hubs,'External browser',self.external_browser); button(hubs,'Workspace',self.workspace_dialog)
        layout.addLayout(nav); layout.addLayout(hubs); layout.addWidget(self.tabs,1); self.setCentralWidget(panel)
        self.setStyleSheet('QWidget{background:#101827;color:#e6efff;font:14px "Segoe UI"} QPushButton{background:#263b60;border:0;border-radius:6px;padding:9px} QPushButton:hover{background:#405e91} QLineEdit{background:#202c44;padding:9px;border:1px solid #50668a;border-radius:6px} QTabBar::tab{padding:10px;background:#26344c} QTabBar::tab:selected{background:#405e91}')
        self.add_tab(); self.hub(self.foundation.get(self.workspace,'home','Home'))
    def view(self): return self.tabs.currentWidget()
    def add_tab(self,url=None,private=False,mail=False):
        view=QWebEngineView(); page=MailPage(self.mail_profile,view) if mail else QWebEnginePage(self.private if private else self.profile,view); view.setPage(page); view.private_mode=private or mail; view.mail_mode=mail
        page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,False)
        self.tabs.addTab(view,'Mail' if mail else ('Private' if private else 'New tab')); self.tabs.setCurrentWidget(view)
        view.titleChanged.connect(lambda title,v=view:self.title_for(v,title)); view.urlChanged.connect(lambda _:self.sync()); view.loadFinished.connect(lambda ok,v=view:self.record(v,ok))
        if url: view.setUrl(QUrl(url))
        else: self.hub('Home')
    def title_for(self,v,title):
        i=self.tabs.indexOf(v)
        if i>=0:self.tabs.setTabText(i,('Mail: ' if v.mail_mode else ('Private: ' if v.private_mode else ''))+(title or 'New tab')[:35])
    def sync(self,*_):
        v=self.view()
        if v:self.address.setReadOnly(v.mail_mode); self.address.setText(v.url().toString() if v.url().scheme() in ('http','https') else '')
    def navigate(self):
        if not self.view() or self.view().mail_mode: return
        try:
            url=destination(self.address.text())
            if url:self.view().setUrl(QUrl(url))
        except ValueError as exc: QMessageBox.warning(self,'Address',str(exc))
    def hub(self,name):
        v=self.view()
        if not v:return
        if name=='Mail': self.open_mail(); return
        if v.mail_mode: self.add_tab(); v=self.view()
        links=HUBS.get(name,[pair for pairs in HUBS.values() for pair in pairs]); cards=''.join(f'<a href="{url}">{title}</a>' for title,url in links)
        v.setHtml(f'''<!doctype html><meta charset="utf-8"><title>{name} Hub</title><style>body{{background:#101827;color:#e4efff;font:20px sans-serif;padding:7%}} h1{{font-size:48px}} a{{display:inline-block;background:#263b60;color:white;padding:20px;margin:8px;border-radius:12px;text-decoration:none}} p{{color:#a3b9dc}}</style><h1>Retro Relay / {name}</h1><p>Gaming · Anime · Communication</p><p>Use Open Mail to start the isolated local mail preview.</p>{cards}''')
    def record(self,v,ok):
        if not self.closing and ok and not v.private_mode and v.url().scheme() in ('http','https'): self.store.visit(v.url().toString(),v.title())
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
        v=self.tabs.widget(i); self.tabs.removeTab(i); v.stop(); v.deleteLater()
    def launch_component(self,name):
        try:
            self.components.start(name)
            self.statusBar().showMessage(name + ' launch requested',3000)
        except (OSError,ValueError,RuntimeError) as exc:
            QMessageBox.warning(self,'Component launch',str(exc))
    def open_mail(self):
        if self.closing or self.mail_pending: return
        for i in range(self.tabs.count()):
            if self.tabs.widget(i).mail_mode and self.components.running('mail'):
                self.tabs.setCurrentIndex(i); return
        try:
            self.components.start('mail')
        except (OSError,ValueError,RuntimeError) as exc:
            QMessageBox.warning(self,'Mail',str(exc)); return
        self.mail_attempts=0; self.mail_pending=True
        self.poll_mail()
    def poll_mail(self):
        if self.closing: return
        if self.components.mail_ready():
            self.mail_pending=False; self.add_tab(MAIL_URL,mail=True); return
        self.mail_attempts+=1
        if self.mail_attempts>=30 or not self.components.running('mail'):
            self.mail_pending=False
            QMessageBox.warning(self,'Mail','Mail did not become ready. Inspect mail.log in the installation folder.'); return
        QTimer.singleShot(500,self.poll_mail)
    def diagnostics(self):
        QMessageBox.information(self,'Local diagnostics',hardware_report()+'\n\n'+self.components.status()+'\n\nWebGPU and media support depend on the Qt engine and site. No hardware capability is guaranteed.')
    def performance_dialog(self):
        name,ok=QInputDialog.getItem(self,'Performance','Saved preference (memory target is advisory only)',list(PROFILES),list(PROFILES).index(self.performance),False)
        if ok:
            self.performance=name
            self.foundation.set(self.workspace,'performance',name)
            self.statusBar().showMessage(f"{name}: advisory memory target {PROFILES[name]['target_mb']} MB; no hard limit applied",8000)
    def workspace_dialog(self):
        choices=['Switch profile (preferences only)','Create profile','Startup workspace','Gaming preferences','Anime preferences','Mail workspace label','Backup preferences']
        action,ok=QInputDialog.getItem(self,'Local workspace','Profiles do not isolate browser cookies/history or authenticate users.',choices,0,False)
        if not ok: return
        try:
            if action==choices[0]:
                rows=self.foundation.profiles(); names=[name for _,name in rows]
                name,ok=QInputDialog.getItem(self,'Profile','Select preferences profile',names,0,False)
                if ok:
                    self.workspace=rows[names.index(name)][0]; self.foundation.activate(self.workspace)
                    self.performance=self.foundation.get(self.workspace,'performance','Balanced')
                    self.statusBar().showMessage('Preferences profile: '+name,5000)
            elif action==choices[1]:
                name,ok=QInputDialog.getText(self,'Create profile','Local display name')
                if ok:
                    self.workspace=self.foundation.create(name); self.foundation.activate(self.workspace); self.performance='Balanced'
            elif action==choices[2]:
                value,ok=QInputDialog.getItem(self,'Startup','Startup workspace',['Home','Gaming','Anime'],0,False)
                if ok: self.foundation.set(self.workspace,'home',value)
            elif action==choices[6]:
                folder=QFileDialog.getExistingDirectory(self,'Save preferences backup')
                if folder: QMessageBox.information(self,'Backup',str(self.foundation.backup(folder)))
            else:
                key={choices[3]:'gaming',choices[4]:'anime',choices[5]:'mail_label'}[action]
                value,ok=QInputDialog.getText(self,action,'Local preference label (no passwords or secrets)',text=self.foundation.get(self.workspace,key))
                if ok: self.foundation.set(self.workspace,key,value)
        except (ValueError,OSError,sqlite3.Error) as exc: QMessageBox.warning(self,'Workspace',str(exc))
    def external_browser(self):
        v=self.view()
        if not v or v.private_mode or v.url().scheme() not in ('http','https'): return
        if QMessageBox.question(self,'External browser','Open this address in your system browser?')==QMessageBox.StandardButton.Yes:
            QDesktopServices.openUrl(v.url())
    def closeEvent(self,event):
        self.closing=True
        while self.tabs.count():
            v=self.tabs.widget(0); self.tabs.removeTab(0); v.stop(); v.deleteLater()
        QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
        self.components.stop_mail(); self.store.close(); self.foundation.close(); super().closeEvent(event)
if __name__=='__main__':
    app=QApplication(sys.argv); w=Window(); w.show(); sys.exit(app.exec())
