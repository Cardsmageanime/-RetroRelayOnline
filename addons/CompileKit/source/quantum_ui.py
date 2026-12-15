from PySide6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QInputDialog,QMessageBox,QFileDialog
from PySide6.QtCore import Qt
from quantum import eligible_tabs
from fusion_ui import FusionDialog
from titan_ui import TitanDialog
from sentinel_ui import SentinelDialog

class QuantumDialog(QDialog):
    def __init__(self,w):
        super().__init__(w);self.w=w;self.setWindowTitle('Quantum Center');layout=QVBoxLayout(self)
        for name,fn in [('Workspace summary',self.summary),('Add task',self.add),('Manage tasks',self.manage),('Export gaming/anime collection',self.export),('Import collection',self.import_),('Gaming and anime library',lambda:FusionDialog(w).exec()),('Mail and performance',lambda:TitanDialog(w).exec()),('Privacy and releases',lambda:SentinelDialog(w).exec()),('Find regular tab',self.find_tab),('Background tab assessment',self.background),('Freeze eligible inactive tabs',w.freeze_tabs),('Close',self.reject)]:
            b=QPushButton(name);b.clicked.connect(fn);layout.addWidget(b)
    def info(self,title,message):
        box=QMessageBox(self);box.setWindowTitle(title);box.setTextFormat(Qt.TextFormat.PlainText);box.setText(message);box.exec()
    def summary(self):
        self.info('Workspace summary','\n'.join(f'{k}: {v}' for k,v in self.w.quantum.summary(self.w.workspace).items()))
    def add(self):
        title,ok=QInputDialog.getText(self,'New task','Title')
        if ok:
            try:self.w.quantum.add_task(self.w.workspace,title)
            except ValueError as e:self.info('Task',str(e))
    def manage(self):
        rows=self.w.quantum.tasks(self.w.workspace)
        if not rows:return self.info('Tasks','No tasks yet')
        labels=[f'{i+1}. {"Done" if r[2] else "Open"} | {r[1]}' for i,r in enumerate(rows)]
        choice,ok=QInputDialog.getItem(self,'Tasks','Choose task',labels,0,False)
        if not ok:return
        ident,_,done=rows[labels.index(choice)]
        action,ok=QInputDialog.getItem(self,'Task','Action',['Toggle completion','Delete'],0,False)
        if ok:
            if action=='Delete':
                if QMessageBox.question(self,'Delete task','Delete selected task?')==QMessageBox.StandardButton.Yes:self.w.quantum.remove(self.w.workspace,ident)
            else:self.w.quantum.finish(self.w.workspace,ident,not done)
    def export(self):
        if QMessageBox.question(self,'Export collection','Export titles and URLs in plaintext? URLs may contain sensitive information. No mail or passwords are included.')!=QMessageBox.StandardButton.Yes:return
        p,_=QFileDialog.getSaveFileName(self,'Export new collection','collection.json','JSON (*.json)')
        if p:
            try:self.info('Export',f'{self.w.quantum.export_collection(self.w.workspace,p)} entries exported')
            except (ValueError,OSError) as e:self.info('Export failed',str(e))
    def import_(self):
        p,_=QFileDialog.getOpenFileName(self,'Import collection','','JSON (*.json)')
        if p and QMessageBox.question(self,'Import collection','Add validated entries to this workspace? Existing matching entries are kept. No links are opened.')==QMessageBox.StandardButton.Yes:
            try:self.info('Import',f'{self.w.quantum.import_collection(self.w.workspace,p)} new entries imported')
            except (ValueError,OSError) as e:self.info('Import failed',str(e))
    def find_tab(self):
        rows=[(i,self.w.tabs.tabText(i)) for i in range(self.w.tabs.count()) if not self.w.tabs.widget(i).private_mode and not self.w.tabs.widget(i).mail_mode]
        if not rows:return self.info('Tabs','No regular tabs')
        labels=[f'{i+1}. {title}' for i,title in rows]
        choice,ok=QInputDialog.getItem(self,'Find tab','Choose regular tab',labels,0,False)
        if ok:self.w.tabs.setCurrentIndex(rows[labels.index(choice)][0])
    def background(self):
        tabs=[]
        for i in range(self.w.tabs.count()):
            v=self.w.tabs.widget(i)
            tabs.append({'private':v.private_mode,'mail':v.mail_mode,'loading':v.loading,'audible':v.page().recentlyAudible()})
        n=len(eligible_tabs(tabs,self.w.tabs.currentIndex()))
        self.info('Background tab assessment',f'{n} regular inactive tabs are candidates. Qt visibility and recommended lifecycle state are checked before actual freezing. No hard resource limits.')
