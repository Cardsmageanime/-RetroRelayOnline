"""Evolution Center: native controls for local preferences and discovery."""
from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QLabel
from evolution import POSITIONS
import sqlite3

class EvolutionDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w = window
        self.setWindowTitle('Evolution Center')
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel('Local tools — no live mail connection or account sync.'))
        for name,fn in [('Gaming shortcuts',lambda:self.links('Gaming')),('Anime shortcuts',lambda:self.links('Anime')),('Wallpaper alignment',self.position),('Mail TLS configuration',self.mail),('Reopen last regular tab',self.reopen),('Session summary',self.summary)]:
            b=QPushButton(name); b.clicked.connect(fn); layout.addWidget(b)
        b=QPushButton('Close'); b.clicked.connect(self.accept); layout.addWidget(b)

    def links(self,kind):
        w=self.w; rows=w.evolution.links(w.workspace,kind)
        action,ok=QInputDialog.getItem(self,kind,'Action',['Add','Open','Remove'],0,False)
        if not ok:return
        try:
            if action=='Add':
                title,ok=QInputDialog.getText(self,kind,'Shortcut name')
                if not ok:return
                url,ok=QInputDialog.getText(self,kind,'HTTPS website')
                if ok:w.evolution.add_link(w.workspace,kind,title,url)
            elif rows:
                choices=[f'{i+1}. {r[1]}' for i,r in enumerate(rows)]
                item,ok=QInputDialog.getItem(self,kind,'Shortcut',choices,0,False)
                if not ok:return
                row=rows[choices.index(item)]
                if action=='Open': w.add_tab(row[2]); self.accept()
                elif QMessageBox.question(self,kind,'Remove this shortcut?')==QMessageBox.StandardButton.Yes:w.evolution.remove_link(w.workspace,row[0])
            else: QMessageBox.information(self,kind,'No saved shortcuts.')
        except (ValueError,sqlite3.Error) as exc: QMessageBox.warning(self,kind,str(exc))

    def position(self):
        value,ok=QInputDialog.getItem(self,'Wallpaper','Alignment',list(POSITIONS),0,False)
        if ok:
            self.w.foundation.set(self.w.workspace,'wallpaper_position',value)
            self.w.add_tab(); self.accept()

    def mail(self):
        w=self.w; rows=w.nexus.accounts(w.workspace)
        if not rows:return QMessageBox.information(self,'Mail','Add an account in Nexus first.')
        choices=[r[1] for r in rows]
        name,ok=QInputDialog.getItem(self,'Mail','Account (configuration only)',choices,0,False)
        if not ok:return
        ident=rows[choices.index(name)][0]
        imap,smtp,mode=w.evolution.tls(w.workspace,ident)
        imap,ok=QInputDialog.getInt(self,'Mail','IMAP implicit TLS port',imap,1,65535)
        if not ok:return
        smtp,ok=QInputDialog.getInt(self,'Mail','SMTP port',smtp,1,65535)
        if not ok:return
        modes=['Implicit TLS','STARTTLS']
        mode,ok=QInputDialog.getItem(self,'Mail','SMTP TLS mode',modes,modes.index(mode),False)
        if ok:
            w.evolution.set_tls(w.workspace,ident,imap,smtp,mode)
            QMessageBox.information(self,'Mail','Settings saved. No network connection performed.')

    def reopen(self):
        self.accept(); self.w.reopen_closed()

    def summary(self):
        w=self.w
        views=[w.tabs.widget(i) for i in range(w.tabs.count())]
        QMessageBox.information(self,'Session summary',f'Regular tabs: {sum(not v.private_mode for v in views)}\nPrivate tabs: {sum(v.private_mode and not v.mail_mode for v in views)}\nMail tabs: {sum(v.mail_mode for v in views)}\nReopenable regular tabs: {len(w.closed_tabs)}\nCounts only; no CPU/RAM measurement.')
