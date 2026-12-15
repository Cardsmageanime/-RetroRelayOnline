"""Retro Relay Online 200.0.0 — shared Qt browser preview."""
import sys, os, json, subprocess, sqlite3
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QTimer, QCoreApplication, QEvent
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QLineEdit,QTabWidget,QMessageBox,QListWidget,QDialog,QLabel,QFileDialog,QInputDialog)
from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings,QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QDesktopServices, QShortcut, QKeySequence
from diagnostics import hardware_report, PROFILES
from mail_policy import mail_allowed
from core import Store,destination
from foundation import Foundation
from integration import Components, MAIL_URL
from themes import PALETTES, palette, stylesheet, wallpaper_data
from privacy import assess
from performance import can_freeze
from html import escape
from fusion import Fusion, DIRECTORY, search_url
from fusion_ui import FusionDialog
from ascension import Ascension
from ascension_ui import AscensionDialog
from nexus import Nexus
from nexus_ui import NexusDialog
from horizon import wallpaper_css
from horizon_ui import HorizonDialog
from evolution import Evolution, remember_closed, position_css
from evolution_ui import EvolutionDialog
from phoenix import Phoenix, duplicate_url
from phoenix_ui import PhoenixDialog
from vanguard import Vanguard
from vanguard_ui import VanguardDialog
from titan import Titan
from titan_ui import TitanDialog
from sentinel import Sentinel
from sentinel_ui import SentinelDialog
from quantum import Quantum
from quantum_ui import QuantumDialog
from eternity import Eternity
from eternity_ui import EternityDialog
from genesis_ui import GenesisDialog
from infinity_ui import InfinityDialog
ROOT=Path(sys.executable if getattr(sys,"frozen",False) else __file__).resolve().parent
HUBS={'Gaming':[('Steam','https://store.steampowered.com'),('GOG','https://www.gog.com'),('Epic','https://store.epicgames.com'),('Twitch','https://www.twitch.tv'),('Kick','https://kick.com')], 'Anime':[('AniList','https://anilist.co'),('MyAnimeList','https://myanimelist.net'),('Crunchyroll','https://www.crunchyroll.com'),('Toei Animation','https://www.toei-animation.com')], 'Mail':[]}
HUBS.update(DIRECTORY)
class MailInterceptor(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        if not mail_allowed(info.requestUrl().toString()):
            info.block(True)

class MailPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, is_main):
        return mail_allowed(url.toString())

class BrowserPage(QWebEnginePage):
    def __init__(self, profile, view, window):
        super().__init__(profile,view); self.window=window
    def acceptNavigationRequest(self,url,kind,is_main):
        if not is_main: return True
        if url.scheme()=='http' and self.window.sentinel.https_only(self.window.workspace):
            self.window.statusBar().showMessage('HTTP blocked by HTTPS-only mode',6000); return False
        if self.window.titan.blocked(self.window.workspace,url.toString()):
            self.window.statusBar().showMessage('Blocked by your local domain list',6000); return False
        status, reason=assess(url.toString())
        if status=='block':
            self.window.statusBar().showMessage(reason,6000); return False
        if status=='warn' and self.window.foundation.get(self.window.workspace,'warnings','on')=='on':
            return QMessageBox.question(self.window,'Navigation warning',reason+'\nContinue to '+url.host()+'?')==QMessageBox.StandardButton.Yes
        return True

class Window(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('Retro Relay Online 200.0.0 | Preview'); self.resize(1250,800)
        self.components=Components(ROOT); self.mail_attempts=0; self.closing=False; self.mail_pending=False; self.performance="Balanced"
        self.foundation=Foundation(Path(os.environ.get('LOCALAPPDATA',str(Path.home()))) / 'RetroRelayOnline' / 'foundation.sqlite')
        self.fusion=Fusion(self.foundation); self.ascension=Ascension(self.foundation); self.nexus=Nexus(self.foundation); self.evolution=Evolution(self.foundation); self.phoenix=Phoenix(self.foundation); self.vanguard=Vanguard(self.foundation); self.titan=Titan(self.foundation); self.sentinel=Sentinel(self.foundation); self.quantum=Quantum(self.foundation); self.eternity=Eternity(self.foundation); self.closed_tabs=[]; self.download_log=[]; self.workspace=self.foundation.active(); self.performance=self.foundation.get(self.workspace,'performance','Balanced')
        self.store=Store(ROOT/'browser.sqlite'); self.private=QWebEngineProfile(self); self.private.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile=QWebEngineProfile('retro-relay-2000',self); self.profile.setPersistentStoragePath(str(ROOT/'profile')); self.profile.setCachePath(str(ROOT/'cache'))
        self.mail_profile=QWebEngineProfile(self); self.mail_filter=MailInterceptor(self.mail_profile); self.mail_profile.setUrlRequestInterceptor(self.mail_filter)
        for profile in (self.profile,self.private,self.mail_profile):
            profile.downloadRequested.connect(lambda request, regular=profile is self.profile: self.download(request,regular))
        self.tabs=QTabWidget(); self.tabs.setTabsClosable(True); self.tabs.tabCloseRequested.connect(self.close_tab); self.tabs.currentChanged.connect(self.sync)
        self.address=QLineEdit(); self.address.setPlaceholderText('Search or enter website'); self.address.returnPressed.connect(self.navigate)
        panel=QWidget(); layout=QVBoxLayout(panel); nav=QHBoxLayout(); hubs=QHBoxLayout()
        def button(row,label,fn):
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        for label,fn in [('Back',lambda:self.view().back()),('Forward',lambda:self.view().forward()),('Reload',lambda:self.view().reload()),('Home',lambda:self.hub('Home')),('+ Tab',lambda:self.add_tab()),('Private',lambda:self.add_tab(private=True))]: button(nav,label,fn)
        nav.addWidget(self.address,1); button(nav,'Go',self.navigate); button(nav,'Bookmark',self.bookmark)
        for name in ['Home','Gaming','Anime','Mail']: button(hubs,name,lambda checked=False,n=name:self.hub(n))
        button(hubs,'Infinity Center',lambda:InfinityDialog(self).exec())
        button(hubs,'Theme Studio',self.theme_dialog)
        button(hubs,'Workspace',self.workspace_dialog)
        menus = {
            'Browser': [('Bookmarks',lambda:self.show_list('bookmarks')),('History',lambda:self.show_list('history')),('External browser',self.external_browser),('Privacy',self.privacy_dialog)],
            'Services': [('Original Gaming',lambda:self.launch_component('gaming')),('Original Anime',lambda:self.launch_component('anime')),('Open Mail',self.open_mail),('Workspace center',self.workspace_center)],
            'Performance': [('Diagnostics',self.diagnostics),('Performance profile',self.performance_dialog),('Freeze inactive tabs',self.freeze_tabs)],
            'Centers': [(name,lambda cls=cls:cls(self).exec()) for name,cls in [('Fusion',FusionDialog),('Ascension',AscensionDialog),('Nexus',NexusDialog),('Horizon',HorizonDialog),('Evolution',EvolutionDialog),('Phoenix',PhoenixDialog),('Vanguard',VanguardDialog),('Titan',TitanDialog),('Sentinel',SentinelDialog),('Quantum',QuantumDialog),('Eternity',EternityDialog),('Genesis Prime',GenesisDialog),('Infinity',InfinityDialog)]]}
        for menu_name, actions in menus.items():
            menu=self.menuBar().addMenu(menu_name)
            for label, fn in actions:
                menu.addAction(label).triggered.connect(lambda checked=False, action=fn:action())
        layout.addLayout(nav); layout.addLayout(hubs); layout.addWidget(self.tabs,1); self.setCentralWidget(panel)
        self.tabs.tabBar().setMovable(True)
        self.shortcuts=[]
        for key, action in [('Ctrl+L', self.focus_address), ('Ctrl+T', self.add_tab), ('Ctrl+W', lambda:self.close_tab(self.tabs.currentIndex())), ('Ctrl+F', self.find_page), ('Ctrl+Tab', self.next_tab), ('Ctrl+Shift+T', self.reopen_closed), ('Ctrl+Shift+D', self.duplicate_regular), ('Ctrl+Shift+Q', lambda:QuantumDialog(self).exec()), ('Ctrl+Shift+E', lambda:EternityDialog(self).exec()), ('Ctrl+Shift+I', lambda:InfinityDialog(self).exec())]:
            shortcut=QShortcut(QKeySequence(key),self); shortcut.activated.connect(action); self.shortcuts.append(shortcut)
        self.apply_theme()
        self.add_tab(); self.hub(self.foundation.get(self.workspace,'home','Home'))
    def duplicate_regular(self):
        v=self.view()
        if v:
            url=duplicate_url(v.url().toString(),v.private_mode,v.mail_mode)
            if url:self.add_tab(url)
    def reopen_closed(self):
        if self.closed_tabs: self.add_tab(self.closed_tabs.pop())
    def focus_address(self):
        if self.view() and not self.view().mail_mode:
            self.address.setFocus(); self.address.selectAll()
    def next_tab(self):
        if self.tabs.count(): self.tabs.setCurrentIndex((self.tabs.currentIndex()+1)%self.tabs.count())
    def find_page(self):
        v=self.view()
        if not v or v.mail_mode: return
        text,ok=QInputDialog.getText(self,'Find in page','Text (empty clears search)')
        if ok: v.page().findText(text)
    def view(self): return self.tabs.currentWidget()
    def add_tab(self,url=None,private=False,mail=False):
        view=QWebEngineView(); page=MailPage(self.mail_profile,view) if mail else BrowserPage(self.private if private else self.profile,view,self); view.setPage(page); view.private_mode=private or mail; view.mail_mode=mail; view.loading=False
        view.loadStarted.connect(lambda v=view:setattr(v,"loading",True)); view.loadFinished.connect(lambda ok,v=view:setattr(v,"loading",False))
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
        if v and v.page().lifecycleState()!=QWebEnginePage.LifecycleState.Active: v.page().setLifecycleState(QWebEnginePage.LifecycleState.Active)
        if v:self.address.setReadOnly(v.mail_mode); self.address.setText(v.url().toString() if v.url().scheme() in ('http','https') else '')
    def navigate(self):
        if not self.view() or self.view().mail_mode: return
        try:
            url=destination(self.address.text())
            if url:
                if url.startswith("https://duckduckgo.com/?") and not self.address.text().strip().startswith("https://duckduckgo.com/"):
                    url=search_url(self.foundation.get(self.workspace,"search","DuckDuckGo"),self.address.text())
                self.view().setUrl(QUrl(url))
        except ValueError as exc: QMessageBox.warning(self,'Address',str(exc))
    def hub(self,name):
        v=self.view()
        if not v:return
        if name=='Mail': self.open_mail(); return
        if v.mail_mode: self.add_tab(); v=self.view()
        v.hub_name=name; bg,fg,panel,hover=palette(self.theme_name()); wall=self.wallpaper(); background=f'background-image:url({wall});'+wallpaper_css(self.foundation.get(self.workspace,'wallpaper_fit','Cover'))+position_css(self.foundation.get(self.workspace,'wallpaper_position','Center'))+'background-attachment:fixed;' if wall else ''; links=HUBS.get(name,[pair for pairs in HUBS.values() for pair in pairs]); cards=''.join(f'<a href="{url}">{title}</a>' for title,url in links)
        v.setHtml(f'''<!doctype html><meta charset="utf-8"><title>{name} Hub</title><style>body{{background:{bg};color:{fg};{background}font:20px sans-serif;padding:7%}} h1{{font-size:48px}} a{{display:inline-block;background:{panel};color:{fg};padding:20px;margin:8px;border-radius:12px;text-decoration:none}} p{{color:{fg};background:{panel};padding:10px}}</style><h1>Retro Relay / {name}</h1><p>Gaming · Anime · Communication</p><p>Use Open Mail to start the isolated local mail preview.</p>{cards}''')
    def record(self,v,ok):
        if not self.closing and ok and not v.private_mode and not v.mail_mode and v.url().scheme() in ('http','https'): self.store.visit(v.url().toString(),v.title())
    def bookmark(self):
        v=self.view()
        if not v.private_mode and not v.mail_mode and v.url().scheme() in ('http','https'): self.store.bookmark(v.url().toString(),v.title()); self.statusBar().showMessage('Bookmark saved',3000)
    def show_list(self,kind):
        d=QDialog(self); d.setWindowTitle(kind.title()); d.resize(700,400); l=QVBoxLayout(d); items=QListWidget(); rows=self.store.entries(kind)
        for title,url in rows: items.addItem(f'{title} — {url}')
        l.addWidget(items); items.itemDoubleClicked.connect(lambda item:(self.add_tab(rows[items.row(item)][1]),d.accept()))
        if kind=='history':
            b=QPushButton('Clear local history'); l.addWidget(b); b.clicked.connect(lambda:(self.store.clear_history(),d.accept()))
        d.exec()
    def download(self,request,regular=False):
        path,_=QFileDialog.getSaveFileName(self,'Save download',str(Path.home()/'Downloads'/request.downloadFileName()))
        if path:
            request.setDownloadDirectory(str(Path(path).parent)); request.setDownloadFileName(Path(path).name)
            if regular:
                entry={'profile':self.workspace,'name':Path(path).name,'state':'Requested','received':0}
                self.download_log.append(entry)
                if len(self.download_log)>200:self.download_log.pop(0)
                def update(*_):
                    entry.update(state=request.state().name,received=request.receivedBytes())
                request.stateChanged.connect(update); request.receivedBytesChanged.connect(update)
            request.accept()
        else: request.cancel()
    def close_tab(self,i):
        if not 0<=i<self.tabs.count(): return
        if self.tabs.count()==1:self.add_tab()
        v=self.tabs.widget(i); remember_closed(self.closed_tabs,v.url().toString(),v.private_mode,v.mail_mode); self.tabs.removeTab(i); v.stop(); v.deleteLater()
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
                    self.closed_tabs.clear(); self.workspace=rows[names.index(name)][0]; self.foundation.activate(self.workspace)
                    self.performance=self.foundation.get(self.workspace,'performance','Balanced'); self.apply_theme()
                    self.statusBar().showMessage('Preferences profile: '+name,5000)
            elif action==choices[1]:
                name,ok=QInputDialog.getText(self,'Create profile','Local display name')
                if ok:
                    self.closed_tabs.clear(); self.workspace=self.foundation.create(name); self.foundation.activate(self.workspace); self.performance='Balanced'; self.apply_theme()
            elif action==choices[2]:
                value,ok=QInputDialog.getItem(self,'Startup','Startup workspace',['Home','Gaming','Anime'],0,False)
                if ok: self.foundation.set(self.workspace,'home',value)
            elif action==choices[6]:
                folder=QFileDialog.getExistingDirectory(self,'Save unencrypted workspace backup (includes drafts and sessions)')
                if folder: QMessageBox.information(self,'Backup',str(self.foundation.backup(folder)))
            else:
                key={choices[3]:'gaming',choices[4]:'anime',choices[5]:'mail_label'}[action]
                value,ok=QInputDialog.getText(self,action,'Local preference label (no passwords or secrets)',text=self.foundation.get(self.workspace,key))
                if ok: self.foundation.set(self.workspace,key,value)
        except (ValueError,OSError,sqlite3.Error) as exc: QMessageBox.warning(self,'Workspace',str(exc))
    def theme_name(self):
        return self.foundation.get(self.workspace,'theme','Relay Midnight')
    def apply_theme(self):
        self.setStyleSheet(stylesheet(self.theme_name()))
    def wallpaper_path(self):
        return self.foundation.path.parent / ('wallpaper-'+self.workspace+'.img')
    def wallpaper(self):
        try: return wallpaper_data(self.wallpaper_path())
        except (OSError,ValueError): return ''
    def theme_dialog(self):
        action,ok=QInputDialog.getItem(self,'Theme Studio','Free visual customization',['Choose palette','Choose local wallpaper','Remove wallpaper'],0,False)
        if not ok: return
        try:
            if action=='Choose palette':
                name,ok=QInputDialog.getItem(self,'Palette','Choose a free theme',list(PALETTES),0,False)
                if not ok: return
                self.foundation.set(self.workspace,'theme',name); self.apply_theme()
            elif action=='Choose local wallpaper':
                path,_=QFileDialog.getOpenFileName(self,'Local wallpaper','','Images (*.png *.jpg *.jpeg)')
                if not path: return
                import base64
                data=wallpaper_data(path); self.wallpaper_path().write_bytes(base64.b64decode(data.split(',',1)[1]))
            else: self.wallpaper_path().unlink(missing_ok=True)
            self.add_tab(); self.hub('Home')
        except (OSError,ValueError) as exc: QMessageBox.warning(self,'Theme Studio',str(exc))
    def privacy_dialog(self):
        action,ok=QInputDialog.getItem(self,'Privacy','Basic URL warnings are not a phishing scanner.',['Enable URL warnings','Disable optional URL warnings','Clear local history'],0,False)
        if not ok: return
        if action=='Clear local history':
            if QMessageBox.question(self,'History','Clear local navigation history? Cookies are not cleared.')==QMessageBox.StandardButton.Yes: self.store.clear_history()
        else: self.foundation.set(self.workspace,'warnings','on' if action.startswith('Enable') else 'off')
    def freeze_tabs(self):
        count=0
        for i in range(self.tabs.count()):
            v=self.tabs.widget(i); p=v.page()
            if can_freeze(active=v==self.view(),private=v.private_mode,mail=v.mail_mode,audible=p.recentlyAudible(),loading=v.loading) and not p.isVisible() and p.recommendedState()!=QWebEnginePage.LifecycleState.Active:
                p.setLifecycleState(QWebEnginePage.LifecycleState.Frozen); count+=1
        self.statusBar().showMessage(f'Frozen {count} eligible background tabs; selecting one resumes it.',6000)
    def workspace_center(self):
        choice,ok=QInputDialog.getItem(self,'Workspace center','Choose destination',['Home','Gaming','Anime','Mail','Original Gaming','Original Anime','Local profile settings'],0,False)
        if not ok:return
        if choice=='Local profile settings':self.workspace_dialog()
        elif choice.startswith('Original '):self.launch_component(choice.split()[-1].lower())
        elif choice=='Mail':self.open_mail()
        else:self.add_tab();self.hub(choice)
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
