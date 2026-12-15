from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QFileDialog
from sentinel import compare_hash,link_warnings
from vanguard_ui import Task

class SentinelDialog(QDialog):
    def __init__(self,w):
        super().__init__(w);self.w=w;self.worker=None;self.setWindowTitle('Sentinel Center');layout=QVBoxLayout(self)
        for name,fn in [('Search gaming library',lambda:self.search('Gaming')),('Search anime library',lambda:self.search('Anime')),('Upcoming releases (7 days)',self.releases),('Theme Studio',w.theme_dialog),('Toggle HTTPS-only navigation',self.https),('Inspect link warnings',self.link),('Verify file SHA-256',self.verify),('Close',self.reject)]:
            b=QPushButton(name);b.clicked.connect(fn);layout.addWidget(b)
    def choose(self,title,rows,labels):
        if not rows:QMessageBox.information(self,title,'No matching entries');return None
        choices=[f'{i+1}. {label}' for i,label in enumerate(labels)]
        value,ok=QInputDialog.getItem(self,title,'Choose',choices,0,False)
        return rows[choices.index(value)] if ok else None
    def search(self,kind):
        q,ok=QInputDialog.getText(self,kind,'Search title')
        if not ok:return
        try:
            rows=self.w.sentinel.search_library(self.w.workspace,kind,q); row=self.choose(kind,rows,[f'{r[1]} — {r[3]}' for r in rows])
            if row:self.w.add_tab(row[2])
        except ValueError as e:QMessageBox.warning(self,'Search',str(e))
    def releases(self):
        rows=self.w.sentinel.upcoming(self.w.workspace); row=self.choose('Release reminders',rows,[f'{r[3]} | {r[1]} | {r[2]}' for r in rows])
        if not row:return
        action,ok=QInputDialog.getItem(self,'Release','Action',['Open link','Dismiss reminder'],0,False)
        if ok:
            if action=='Open link':self.w.add_tab(row[4])
            else:self.w.sentinel.dismiss(self.w.workspace,row[0])
    def https(self):
        enabled=not self.w.sentinel.https_only(self.w.workspace)
        self.w.sentinel.set_https_only(self.w.workspace,enabled)
        QMessageBox.information(self,'HTTPS-only','Enabled for top-level web navigation' if enabled else 'Disabled')
    def link(self):
        url,ok=QInputDialog.getText(self,'Link inspector','URL (not opened)')
        if ok:QMessageBox.information(self,'Local heuristic check','\n'.join(link_warnings(url)) or 'No basic warning found. This does not establish safety.')
    def verify(self):
        if self.worker and self.worker.isRunning():return
        p,_=QFileDialog.getOpenFileName(self,'Choose file')
        if not p:return
        digest,ok=QInputDialog.getText(self,'Verify file','Expected SHA-256 from a trusted source')
        if not ok:return
        self.worker=Task(lambda: 'Digest matches' if compare_hash(p,digest) else 'Digest mismatch — do not trust this file',(),self)
        self.worker.result.connect(lambda result:QMessageBox.information(self,'File verification',result));self.worker.start()
    def reject(self):
        if not self.worker or not self.worker.isRunning():super().reject()
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():event.ignore()
        else:super().closeEvent(event)
