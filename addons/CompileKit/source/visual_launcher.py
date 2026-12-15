"""Launch the original Infinity installation with an optional visual shell."""
import sys
from pathlib import Path
from visual_design import CLASSIC, dashboard, local_action
from icon_pack import svg

def run():
    frozen = bool(getattr(sys, 'frozen', False))
    if frozen:
        root = Path(sys.executable).resolve().parent
    else:
        if len(sys.argv)!=2: raise SystemExit('Usage: visual_launcher.py <Infinity install directory>')
        root=Path(sys.argv[1]).resolve()
    if (root/'VERSION').read_text().strip()!='200.0.0': raise RuntimeError('Infinity 200.0.0 installation required')
    if not frozen:
        sys.path.insert(0,str(root))
    import main as base
    if frozen:
        # Keep browser cache, config and logs beside the executable, not in the
        # temporary extraction directory of a one-file PyInstaller build.
        base.ROOT = root
        if sys.platform == 'win32':
            import ctypes
            original_components = base.Components
            class FrozenComponents(original_components):
                def start(self, name):
                    # External original apps must not inherit the bundled DLL search path.
                    kernel = ctypes.windll.kernel32
                    kernel.SetDllDirectoryW(None)
                    try:
                        return super().start(name)
                    finally:
                        kernel.SetDllDirectoryW(str(sys._MEIPASS))
            base.Components = FrozenComponents
    from PySide6.QtCore import Qt,QUrl,QTimer,QSize,QByteArray
    from PySide6.QtGui import QIcon,QPixmap,QPainter
    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtWidgets import QApplication,QWidget,QHBoxLayout,QVBoxLayout,QPushButton,QLabel,QScrollArea,QStyle,QSizePolicy
    from PySide6.QtWebEngineCore import QWebEnginePage
    from fusion_ui import FusionDialog
    from titan_ui import TitanDialog
    from infinity_ui import InfinityDialog
    from themes import palette
    def qt_icon(label):
        image=QPixmap(64,64);image.fill(Qt.GlobalColor.transparent)
        renderer=QSvgRenderer(QByteArray(svg(label).encode('utf-8')))
        painter=QPainter(image);renderer.render(painter);painter.end()
        return QIcon(image)
    def decorate(w,label):
        w.setIcon(qt_icon(label));w.setIconSize(QSize(22,22))
    # Original installation is unchanged.
    # Use an existing palette key when selected; classic default is session-local.
    class VisualPage(base.BrowserPage):
        def acceptNavigationRequest(self,url,kind,is_main):
            view=self.parent()
            if url.scheme()=='rrvisual':
                key=local_action(url.toString(),internal=bool(getattr(view,'_rr_dashboard',False)) and self.url().scheme()=='data',clicked=kind==QWebEnginePage.NavigationType.NavigationTypeLinkClicked,main_frame=is_main)
                if key and view is self.window.view():
                    QTimer.singleShot(0,lambda:self.window.dispatch(key) if not self.window.closing and view is self.window.view() else None)
                return False
            if is_main and url.scheme()!='data': view._rr_dashboard=False
            return super().acceptNavigationRequest(url,kind,is_main)
    base.BrowserPage=VisualPage
    class VisualWindow(base.Window):
        def __init__(self):
            self._visual_classic=True
            super().__init__()
            self.setWindowTitle('Retro Relay Online v200.0 — Infinity Edition')
            self.resize(1450,870)
            layout=self.centralWidget().layout(); layout.setContentsMargins(8,6,8,6); layout.setSpacing(6)
            nav=layout.itemAt(0).layout()
            standard={'Back':QStyle.StandardPixmap.SP_ArrowBack,'Forward':QStyle.StandardPixmap.SP_ArrowForward,'Reload':QStyle.StandardPixmap.SP_BrowserReload,'Home':QStyle.StandardPixmap.SP_DirHomeIcon,'Bookmark':QStyle.StandardPixmap.SP_DialogYesButton}
            for i in range(nav.count()):
                w=nav.itemAt(i).widget()
                if isinstance(w,QPushButton) and w.text() in standard:
                    label=w.text();decorate(w,label);w.setToolTip(label);w.setAccessibleName(label);w.setText('');w.setFixedWidth(40)
            for i in range(nav.count()):
                w=nav.itemAt(i).widget()
                if isinstance(w,QPushButton) and w.text():decorate(w,w.text())
            hubs=layout.itemAt(1).layout()
            for i in range(hubs.count()):
                w=hubs.itemAt(i).widget()
                if isinstance(w,QPushButton):decorate(w,w.text())
            for item in self.menuBar().actions():
                item.setIcon(qt_icon(item.text()))
                if item.menu():
                    for a in item.menu().actions():a.setIcon(qt_icon(a.text()))
            self.setWindowIcon(qt_icon('infinity'))
            self.tabs.setIconSize(QSize(19,19))
            self.address.addAction(qt_icon('search'),base.QLineEdit.ActionPosition.LeadingPosition)
            layout.removeWidget(self.tabs)
            shell=QWidget(); row=QHBoxLayout(shell);row.setContentsMargins(0,0,0,0);row.setSpacing(8)
            self.sidebar=QScrollArea();self.sidebar.setWidgetResizable(True);self.sidebar.setFixedWidth(216);self.sidebar.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff);self.sidebar.setObjectName('relaySidebar')
            side=QWidget();side.setObjectName('relaySideBody');s=QVBoxLayout(side);s.setContentsMargins(9,9,9,9);s.setSpacing(4)
            brand=QLabel('∞  Retro Relay Online');brand.setObjectName('relayBrand');s.addWidget(brand);caption=QLabel('INFINITY EDITION  ·  200.0');caption.setObjectName('relayCaption');s.addWidget(caption)
            def add(label,fn):
                b=QPushButton(label);decorate(b,label);b.setObjectName('relaySideButton');b.setCursor(Qt.CursorShape.PointingHandCursor);b.clicked.connect(lambda checked=False:fn());s.addWidget(b)
            def section(title,items):
                heading=QWidget();hl=QHBoxLayout(heading);hl.setContentsMargins(0,0,0,0);hl.setSpacing(5)
                mark=QLabel();mark.setPixmap(qt_icon(title).pixmap(17,17));hl.addWidget(mark)
                h=QLabel(title);h.setObjectName('relaySection');hl.addWidget(h,1);s.addWidget(heading)
                for label,fn in items:add(label,fn)
            def web(url):return lambda:self.add_tab(url,private=bool(self.view() and self.view().private_mode and not self.view().mail_mode))
            add('Home',lambda:self.hub('Home'))
            section('GAMING',[('Game Hub',lambda:self.hub('Gaming')),('Twitch',web('https://www.twitch.tv/')),('Kick',web('https://kick.com/')),('YouTube',web('https://www.youtube.com/'))])
            section('COMMUNITY',[(n,web(u)) for n,u in [('Discord','https://discord.com/'),('Reddit','https://www.reddit.com/'),('X','https://x.com/'),('Instagram','https://www.instagram.com/'),('Bluesky','https://bsky.app/')]])
            section('GAME STORES',[(n,web(u)) for n,u in [('Steam','https://store.steampowered.com/'),('GOG','https://www.gog.com/'),('Epic Games','https://store.epicgames.com/')]])
            section('ANIME',[('Anime Hub',lambda:self.hub('Anime')),('Studios / Publishers',lambda:self.hub('Anime')),('Watchlist',lambda:self.dispatch('watchlist'))])
            section('MAIL',[('Open Relay Mail',self.open_mail),('Compose / Local drafts',lambda:self.dispatch('drafts')),('Mail tools',lambda:TitanDialog(self).exec())])
            section('SYSTEM',[('Performance',lambda:self.dispatch('performance')),('Privacy',self.privacy_dialog),('Theme Studio',self.theme_dialog),('Classic gold appearance',self.classic),('Infinity Center',lambda:self.dispatch('infinity')),('Favorites',lambda:self.dispatch('bookmarks'))]);s.addStretch()
            self.sidebar.setWidget(side);row.addWidget(self.sidebar);row.addWidget(self.tabs,1);layout.addWidget(shell,1)
            toggle=QPushButton('Sidebar');decorate(toggle,'sidebar');toggle.clicked.connect(lambda:self.sidebar.setVisible(not self.sidebar.isVisible()));nav.insertWidget(0,toggle)
            self.apply_theme()
        def title_for(self,v,title):
            super().title_for(v,title)
            i=self.tabs.indexOf(v)
            if i>=0:
                label='mail' if v.mail_mode else 'security' if v.private_mode else getattr(v,'hub_name','globe') if getattr(v,'_rr_dashboard',False) else 'globe'
                self.tabs.setTabIcon(i,qt_icon(label))
        def classic(self):
            self._visual_classic=True;self.apply_theme();self.hub('Home')
        def theme_dialog(self):
            self._visual_classic=False;super().theme_dialog();self.apply_theme()
        def colors(self):return CLASSIC if self._visual_classic else palette(self.theme_name())
        def apply_theme(self):
            bg,fg,panel,hover=self.colors()
            self.setStyleSheet(f'''QWidget{{background:{bg};color:{fg};font:14px "Segoe UI"}} QPushButton{{background:{panel};border:1px solid {hover};border-radius:8px;padding:7px 10px}} QPushButton:hover{{background:{hover}}} QPushButton:focus{{border:2px solid #d4af75}} QLineEdit{{background:{bg};border:1px solid {hover};border-radius:8px;padding:8px}} QTabWidget::pane{{border:1px solid {hover};border-radius:8px}} QTabBar::tab{{background:{panel};padding:10px 14px;margin:2px;border-top-left-radius:8px;border-top-right-radius:8px}} QTabBar::tab:selected{{background:{hover};border-top:2px solid #e8bd77}} QScrollArea#relaySidebar{{border:1px solid {hover};border-radius:10px}} QLabel#relayBrand{{font-size:17px;font-weight:700}} QLabel#relayCaption{{font-size:10px;letter-spacing:1px}} QLabel#relaySection{{font-size:11px;font-weight:700;border-top:1px solid {hover};padding-top:9px;margin-top:5px}} QPushButton#relaySideButton{{text-align:left;border:0;padding:7px 10px;background:transparent}} QPushButton#relaySideButton:hover{{background:{hover}}} QMenuBar::item:selected,QMenu::item:selected{{background:{hover}}}''')
        def hub(self,name):
            v=self.view()
            if not v:return
            if name=='Mail':self.open_mail();return
            if v.mail_mode:self.add_tab();v=self.view()
            if name not in ('Home','Gaming','Anime'):name='Home'
            links=base.HUBS.get(name,base.HUBS['Gaming']+base.HUBS['Anime']+ [('YouTube','https://www.youtube.com/'),('Discord','https://discord.com/'),('Reddit','https://www.reddit.com/'),('X','https://x.com/'),('Instagram','https://www.instagram.com/'),('Bluesky','https://bsky.app/')])
            v._rr_dashboard=True;v.hub_name=name
            v.setHtml(dashboard(self.colors(),name,links,self.wallpaper(),v.private_mode))
        def dispatch(self,key):
            v=self.view()
            if key in ('history','bookmarks') and v and v.private_mode:return
            if key in ('gaming','anime'):self.hub(key.title())
            elif key=='mail':self.open_mail()
            elif key=='infinity':InfinityDialog(self).exec()
            elif key=='themes':self.theme_dialog()
            elif key in ('history','bookmarks'):self.show_list(key)
            elif key=='performance':TitanDialog(self).exec()
            elif key=='security':self.privacy_dialog()
            elif key in ('library','watchlist','drafts'):
                d=FusionDialog(self)
                if key=='drafts':d.drafts()
                else:d.library('Gaming' if key=='library' else 'Anime')
    from PySide6.QtCore import QObject,QEvent
    from PySide6.QtWidgets import QDialog
    class DialogIcons(QObject):
        def eventFilter(self,obj,event):
            if event.type()==QEvent.Type.Show and isinstance(obj,QDialog):
                for b in obj.findChildren(QPushButton):
                    if b.text() and b.icon().isNull():decorate(b,b.text())
            return False
    app=QApplication([sys.argv[0]]);filter_=DialogIcons(app);app.installEventFilter(filter_);w=VisualWindow();w.show();sys.exit(app.exec())
if __name__=='__main__':run()
