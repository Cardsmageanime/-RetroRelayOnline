"""Phoenix Center GUI. TLS probes are explicitly requested and run off the GUI thread."""
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QLabel
from phoenix import probe_mail, storage_summary
import sqlite3

class ProbeThread(QThread):
    result = Signal(str)
    def __init__(self,args,parent):
        super().__init__(parent); self.args=args
    def run(self):
        try: self.result.emit(probe_mail(*self.args))
        except Exception as exc: self.result.emit('Connection check failed: '+str(exc))

class PhoenixDialog(QDialog):
    def __init__(self,window):
        super().__init__(window); self.w=window; self.worker=None
        self.setWindowTitle('Phoenix Center'); layout=QVBoxLayout(self)
        layout.addWidget(QLabel('Local collection tools and explicit mail TLS connection checks.'))
        for label,fn in [('Gaming ratings and notes',lambda:self.review('Gaming')),('Anime ratings and notes',lambda:self.review('Anime')),('Free Theme Studio',window.theme_dialog),('Check mail TLS connection',self.probe),('Duplicate regular tab',self.duplicate),('Workspace summary',self.summary)]:
            b=QPushButton(label); b.clicked.connect(fn); layout.addWidget(b)
        self.status=QLabel(''); self.status.setWordWrap(True); layout.addWidget(self.status)
        b=QPushButton('Close'); b.clicked.connect(self.reject); layout.addWidget(b)

    def review(self,kind):
        rows=self.w.phoenix.reviews(self.w.workspace,kind)
        if not rows: return QMessageBox.information(self,kind,'Add items in Fusion first.')
        choices=[f'{i+1}. {r[1]} — {r[3]}/5' for i,r in enumerate(rows)]
        name,ok=QInputDialog.getItem(self,kind,'Item',choices,0,False)
        if not ok:return
        row=rows[choices.index(name)]
        rating,ok=QInputDialog.getInt(self,kind,'Rating (0 = unrated)',row[3],0,5)
        if not ok:return
        notes,ok=QInputDialog.getMultiLineText(self,kind,'Local plaintext notes (not encrypted)',row[4])
        if ok:
            try:self.w.phoenix.review(self.w.workspace,row[0],rating,notes)
            except (ValueError,sqlite3.Error) as exc: QMessageBox.warning(self,kind,str(exc))

    def probe(self):
        if self.worker and self.worker.isRunning():return
        rows=self.w.nexus.accounts(self.w.workspace)
        if not rows:return QMessageBox.information(self,'Mail','Configure an account in Nexus first.')
        choices=[r[1] for r in rows]
        selected,ok=QInputDialog.getItem(self,'Mail','Account',choices,0,False)
        if not ok:return
        row=rows[choices.index(selected)]; imap,smtp,mode=self.w.evolution.tls(self.w.workspace,row[0])
        protocol,ok=QInputDialog.getItem(self,'Mail','Protocol',['IMAP','SMTP'],0,False)
        if not ok:return
        args=(row[2],imap,'IMAP','Implicit TLS') if protocol=='IMAP' else (row[3],smtp,'SMTP',mode)
        if QMessageBox.question(self,'Connection check',f'Connect to {args[0]}:{args[1]} using {args[3]}? No credentials or messages will be transmitted.')!=QMessageBox.StandardButton.Yes:return
        self.status.setText('Checking connection…'); self.worker=ProbeThread(args,self)
        self.worker.result.connect(self.status.setText); self.worker.start()

    def duplicate(self):
        if self.worker and self.worker.isRunning():return
        self.w.duplicate_regular(); self.accept()

    def summary(self):
        counts=storage_summary(self.w.foundation.db,self.w.workspace)
        QMessageBox.information(self,'Workspace summary','\n'.join(f'{k}: {v}' for k,v in counts.items())+'\nLocal counts only; no performance benchmark.')

    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():
            event.ignore(); return
        super().closeEvent(event)

    def reject(self):
        if self.worker and self.worker.isRunning():
            self.status.setText('Connection check is still running. Close after it finishes.'); return
        super().reject()
