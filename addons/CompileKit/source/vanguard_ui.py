"""Vanguard tools; secrets are requested only for a user-confirmed connection."""
from PySide6.QtCore import QThread,Signal
from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QLabel,QLineEdit,QFileDialog
from vanguard import authenticate,sha256_file,download_summary

class Task(QThread):
    result=Signal(str)
    def __init__(self,fn,args,parent):
        super().__init__(parent); self.fn=fn; self.args=args
    def run(self):
        try: result=self.fn(*self.args)
        except Exception: result='Operation failed. Check settings, credentials or file access.'
        finally: self.args=()
        self.result.emit(result)

class VanguardDialog(QDialog):
    def __init__(self,w):
        super().__init__(w); self.w=w; self.worker=None
        self.setWindowTitle('Vanguard Center'); layout=QVBoxLayout(self)
        for title,fn in [('Gaming completion tracker',lambda:self.progress('Gaming')),('Anime episode tracker',lambda:self.progress('Anime')),('Test mail authentication',self.auth),('Calculate file SHA-256',self.hash_file),('Download summary',self.summary),('Theme Studio',w.theme_dialog),('Close',self.reject)]:
            b=QPushButton(title); b.clicked.connect(fn); layout.addWidget(b)
        self.status=QLabel(''); self.status.setWordWrap(True); layout.addWidget(self.status)
    def busy(self): return self.worker is not None and self.worker.isRunning()
    def start(self,fn,args):
        if self.busy():return
        self.status.setText('Operation running'); self.worker=Task(fn,args,self); self.worker.result.connect(self.status.setText); self.worker.start()
    def progress(self,kind):
        rows=self.w.vanguard.items(self.w.workspace,kind)
        if not rows:return QMessageBox.information(self,kind,'Add collection items in Fusion first.')
        choices=[f'{i+1}. {r[1]} ({r[2]}/{r[3]})' for i,r in enumerate(rows)]
        choice,ok=QInputDialog.getItem(self,kind,'Item',choices,0,False)
        if not ok:return
        r=rows[choices.index(choice)]
        target,ok=QInputDialog.getInt(self,kind,'Total goals or episodes',r[3],1,1000000)
        if not ok:return
        amount,ok=QInputDialog.getInt(self,kind,'Completed',min(r[2],target),0,target)
        if ok:self.w.vanguard.progress(self.w.workspace,r[0],amount,target)
    def auth(self):
        if self.busy():return
        rows=self.w.nexus.accounts(self.w.workspace)
        if not rows:return QMessageBox.information(self,'Mail','Configure an account in Nexus first.')
        choices=[r[1] for r in rows]; selected,ok=QInputDialog.getItem(self,'Mail','Account',choices,0,False)
        if not ok:return
        row=rows[choices.index(selected)]; imap,smtp,mode=self.w.evolution.tls(self.w.workspace,row[0])
        protocol,ok=QInputDialog.getItem(self,'Mail','Protocol',['IMAP','SMTP'],0,False)
        if not ok:return
        args=(row[2],imap,'IMAP','Implicit TLS') if protocol=='IMAP' else (row[3],smtp,'SMTP',mode)
        if QMessageBox.question(self,'Verify server','Send credentials to '+args[0]+':'+str(args[1])+' over verified TLS? Use only your trusted provider and an app password if required.')!=QMessageBox.StandardButton.Yes:return
        password,ok=QInputDialog.getText(self,'Mail','Password or app password',QLineEdit.EchoMode.Password)
        if ok and password:self.start(authenticate,(*args,row[1],password))
    def hash_file(self):
        if self.busy():return
        path,_=QFileDialog.getOpenFileName(self,'Select file to hash')
        if path:self.start(sha256_file,(path,))
    def summary(self):
        count,size=download_summary(self.w.download_log,self.w.workspace)
        self.status.setText(f'{count} regular download records; {size:,} bytes received this session.')
    def reject(self):
        if self.busy():return
        super().reject()
    def closeEvent(self,event):
        if self.busy():event.ignore();return
        super().closeEvent(event)
