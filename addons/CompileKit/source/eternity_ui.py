from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QFileDialog,QLineEdit
from eternity import verify_release
from quantum_ui import QuantumDialog

class EternityDialog(QDialog):
    def __init__(self, w):
        super().__init__(w)
        self.w=w
        self.setWindowTitle('Eternity Center')
        layout=QVBoxLayout(self)
        for title, action in [('Encrypted workspace export', self.export), ('Merge encrypted workspace', self.import_), ('Add HTTPS shortcut', self.add), ('Manage shortcuts', self.manage), ('Verify signed release offline', self.verify), ('Quantum management center', lambda:QuantumDialog(w).exec()), ('Close', self.reject)]:
            button=QPushButton(title); button.clicked.connect(action); layout.addWidget(button)
    def info(self, title, message):
        box=QMessageBox(self); box.setWindowTitle(title); box.setTextFormat(Qt.TextFormat.PlainText); box.setText(message); box.exec()
    def password(self):
        return QInputDialog.getText(self, 'Snapshot passphrase', 'Passphrase (12–1024 characters; not saved)', QLineEdit.EchoMode.Password)
    def export(self):
        p,_=QFileDialog.getSaveFileName(self,'Export encrypted library and tasks','workspace.rre','Retro Relay (*.rre)')
        if not p:return
        password,ok=self.password()
        if not ok:return
        again,ok=self.password()
        if not ok:return
        if password!=again:return self.info('Export','Passphrases do not match')
        try:self.info('Export',f'Encrypted library and tasks exported: {self.w.eternity.export(self.w.workspace,p,password)}. No mail or passwords included.')
        except (ValueError,OSError) as e:self.info('Export failed',str(e))
    def import_(self):
        p,_=QFileDialog.getOpenFileName(self,'Merge encrypted library and tasks','','Retro Relay (*.rre)')
        if not p or QMessageBox.question(self,'Merge','Add missing library entries and tasks to this workspace? Existing matches are kept. No links are opened.')!=QMessageBox.StandardButton.Yes:return
        password,ok=self.password()
        if ok:
            try:self.info('Merge',f'New library entries and tasks: {self.w.eternity.import_(self.w.workspace,p,password)}')
            except (ValueError,OSError) as e:self.info('Merge failed',str(e))
    def add(self):
        title,ok=QInputDialog.getText(self,'Shortcut','Title')
        if not ok:return
        url,ok=QInputDialog.getText(self,'Shortcut','HTTPS address')
        if ok:
            try:self.w.eternity.add_shortcut(self.w.workspace,title,url)
            except Exception as e:self.info('Shortcut failed',str(e))
    def manage(self):
        rows=self.w.eternity.shortcuts(self.w.workspace)
        if not rows:return self.info('Shortcuts','No shortcuts')
        labels=[f'{i+1}. {r[1]}' for i,r in enumerate(rows)]
        choice,ok=QInputDialog.getItem(self,'Shortcuts','Choose shortcut',labels,0,False)
        if not ok:return
        ident,title,url=rows[labels.index(choice)]
        action,ok=QInputDialog.getItem(self,'Shortcut',title,['Open','Delete'],0,False)
        if not ok:return
        if action=='Open':self.w.add_tab(url)
        elif QMessageBox.question(self,'Delete','Delete selected shortcut?')==QMessageBox.StandardButton.Yes:self.w.eternity.remove_shortcut(self.w.workspace,ident)
    def verify(self):
        paths=[]
        for title in ('Choose package','Choose signed JSON manifest','Choose raw 64-byte signature'):
            p,_=QFileDialog.getOpenFileName(self,title)
            if not p:return
            paths.append(p)
        key,ok=QInputDialog.getText(self,'Trusted public key','Enter independently verified Ed25519 public key (64 hex characters)')
        if ok:
            try:self.info('Verified',f'Manifest signature and package bytes match for version {verify_release(*paths,key)}. This does not install software or establish that the signer is trustworthy.')
            except (ValueError,OSError,RecursionError) as e:self.info('Verification failed',str(e))
