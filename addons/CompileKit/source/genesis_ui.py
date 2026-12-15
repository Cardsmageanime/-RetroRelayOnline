from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QFileDialog,QLineEdit
from infinity import VERSION
from genesis import export_database,recover_database,rename_workspace,release_order
from eternity import verify_release
from eternity_ui import EternityDialog

class GenesisDialog(QDialog):
    def __init__(self,w):
        super().__init__(w);self.w=w;self.setWindowTitle('Genesis Prime Center')
        layout=QVBoxLayout(self)
        for title,fn in [('Encrypted database backup (all workspaces)',self.backup),('Recover to separate SQLite file',self.recover),('Rename current workspace',self.rename),('Verify signed release and compare version',self.verify),('Eternity Center',lambda:EternityDialog(w).exec()),('Close',self.reject)]:
            button=QPushButton(title);button.clicked.connect(fn);layout.addWidget(button)
    def info(self,message):
        box=QMessageBox(self);box.setTextFormat(Qt.TextFormat.PlainText);box.setText(message);box.exec()
    def password(self):
        return QInputDialog.getText(self,'Backup passphrase','12–1024 characters; not saved',QLineEdit.EchoMode.Password)
    def backup(self):
        if QMessageBox.question(self,'Database backup','Include ALL workspaces, including local drafts and encrypted vault records? Browser cookies and original mail server data are not included.')!=QMessageBox.StandardButton.Yes:return
        p,_=QFileDialog.getSaveFileName(self,'New encrypted backup','workspace.rrg','Genesis backup (*.rrg)')
        if not p:return
        pw,ok=self.password()
        if not ok:return
        again,ok=self.password()
        if not ok:return
        if pw!=again:return self.info('Passphrases do not match')
        try:self.info(f'Encrypted backup created ({export_database(self.w.foundation.db,p,pw)} database bytes). Keep your passphrase safe.')
        except (ValueError,OSError,RuntimeError) as e:self.info(str(e))
    def recover(self):
        p,_=QFileDialog.getOpenFileName(self,'Select encrypted backup','','Genesis backup (*.rrg)')
        if not p:return
        if QMessageBox.question(self,'Recovery','Create a separate PLAINTEXT database containing all backed-up workspaces? This does not replace or activate your current database.')!=QMessageBox.StandardButton.Yes:return
        dest,_=QFileDialog.getSaveFileName(self,'New recovery file','recovered.sqlite','SQLite (*.sqlite)')
        if not dest:return
        pw,ok=self.password()
        if not ok:return
        try:self.info(f'Recovered {recover_database(p,dest,pw)} bytes to a separate file. Store it securely.')
        except (ValueError,OSError,RuntimeError) as e:self.info(str(e))
    def rename(self):
        name,ok=QInputDialog.getText(self,'Rename workspace','New workspace name')
        if ok:
            try:rename_workspace(self.w.foundation,self.w.workspace,name);self.info('Workspace renamed.')
            except ValueError as e:self.info(str(e))
    def verify(self):
        paths=[]
        for label in ('Package','Signed JSON manifest','Raw signature'):
            p,_=QFileDialog.getOpenFileName(self,'Select '+label)
            if not p:return
            paths.append(p)
        key,ok=QInputDialog.getText(self,'Trusted public key','Independently verified 64-character hexadecimal key')
        if not ok:return
        try:
            version=verify_release(*paths,key.strip());self.info(f'Signature and package match. Version {version} is {release_order(version,VERSION)} compared with this build. No installation performed.')
        except (ValueError,OSError,TypeError) as e:self.info(str(e))
