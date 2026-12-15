from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QLabel,QLineEdit,QFileDialog
from vanguard_ui import Task
from titan import make_message,send_message,inbox_headers,inspect_backup,resources

class TitanDialog(QDialog):
    def __init__(self,w):
        super().__init__(w); self.w=w; self.worker=None; self.setWindowTitle('Titan Center'); layout=QVBoxLayout(self)
        for name,fn in [('Log gaming minutes',self.play),('Export game playtime CSV',self.export),('Theme Studio',w.theme_dialog),('Send email draft',lambda:self.mail(True)),('Read recent inbox headers',lambda:self.mail(False)),('Inspect backup',self.backup),('Manage blocked domains',self.blocks),('Resource monitor',lambda:self.start(resources,())),('Gaming mode: freeze eligible background tabs',self.gaming),('Close',self.reject)]:
            b=QPushButton(name); b.clicked.connect(fn); layout.addWidget(b)
        self.status=QLabel(''); self.status.setWordWrap(True); self.status.setTextFormat(__import__('PySide6.QtCore',fromlist=['Qt']).Qt.TextFormat.PlainText); layout.addWidget(self.status)
    def busy(self):return self.worker is not None and self.worker.isRunning()
    def start(self,fn,args):
        if self.busy():return
        self.status.setText('Operation running'); self.worker=Task(fn,args,self); self.worker.result.connect(self.status.setText); self.worker.start()
    def choose(self,title,rows,labels):
        if not rows:QMessageBox.information(self,title,'No entries available.'); return None
        choices=[f'{i+1}. {label}' for i,label in enumerate(labels)]
        value,ok=QInputDialog.getItem(self,title,'Choose',choices,0,False)
        return rows[choices.index(value)] if ok else None
    def play(self):
        rows=self.w.titan.games(self.w.workspace); row=self.choose('Gaming',rows,[f'{r[1]} — {r[2]} min' for r in rows])
        if row:
            amount,ok=QInputDialog.getInt(self,'Playtime','Minutes played',30,1,1440)
            if ok:self.w.titan.add_playtime(self.w.workspace,row[0],amount)
    def export(self):
        p,_=QFileDialog.getSaveFileName(self,'Export game playtime','','CSV (*.csv)')
        if p:
            try:self.w.titan.export_games(self.w.workspace,p); self.status.setText('Exported.')
            except (OSError,ValueError) as e:self.status.setText(str(e))
    def backup(self):
        p,_=QFileDialog.getOpenFileName(self,'Inspect workspace backup','','SQLite (*.sqlite)')
        if p:self.start(inspect_backup,(p,))
    def blocks(self):
        action,ok=QInputDialog.getItem(self,'Domain blocking','Applies to top-level navigation only',['Add','Remove','Show'],0,False)
        if not ok:return
        if action=='Show':self.status.setText('\n'.join(self.w.titan.blocks(self.w.workspace)) or 'No domains blocked');return
        host,ok=QInputDialog.getText(self,'Domain','Domain only, e.g. example.com')
        if ok:
            try:(self.w.titan.block if action=='Add' else self.w.titan.unblock)(self.w.workspace,host)
            except ValueError as e:self.status.setText(str(e))
    def gaming(self):
        self.w.foundation.set(self.w.workspace,'performance','Gaming'); self.w.performance='Gaming'; self.w.freeze_tabs(); self.status.setText('Gaming preference enabled; eligible tabs frozen. No hard CPU/RAM limit.')
    def mail(self,send):
        if self.busy():return
        rows=self.w.nexus.accounts(self.w.workspace); row=self.choose('Mail account',rows,[r[1] for r in rows])
        if not row:return
        imap,smtp,mode=self.w.evolution.tls(self.w.workspace,row[0]); msg=None
        if send:
            drafts=self.w.fusion.drafts(self.w.workspace); draft=self.choose('Draft',drafts,[r[2] for r in drafts])
            if not draft:return
            p=None
            if QMessageBox.question(self,'Attachment','Attach one local file (up to 5 MiB)?')==QMessageBox.StandardButton.Yes:p,_=QFileDialog.getOpenFileName(self,'Choose attachment');
            try:msg=make_message(row[1],draft[1],draft[2],draft[3],p)
            except (ValueError,OSError) as e:self.status.setText(str(e));return
        host,port=(row[3],smtp) if send else (row[2],imap)
        desc=f'Send this draft to {draft[1]}' if send else 'Read up to 20 recent inbox headers'
        if QMessageBox.question(self,'Confirm mail operation',f'{desc} via {host}:{port}? Use only a trusted provider.')!=QMessageBox.StandardButton.Yes:return
        pw,ok=QInputDialog.getText(self,'Mail','Password or app password',QLineEdit.EchoMode.Password)
        if ok and pw:self.start(send_message,(host,port,mode,row[1],pw,msg)) if send else self.start(inbox_headers,(host,port,row[1],pw))
    def reject(self):
        if not self.busy():super().reject()
    def closeEvent(self,event):
        if self.busy():event.ignore()
        else:super().closeEvent(event)
