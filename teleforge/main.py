import csv,sys,json,os,zipfile,urllib.request,urllib.error,re,ast
from pathlib import Path
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QThread,Signal,QStandardPaths,QUrl
from PySide6.QtGui import QIcon,QDesktopServices,QPixmap,QShortcut,QKeySequence
from generator import defaults,normalize,validate,template,files,export,visible_tabs,TEMPLATES

from help_catalog import TOPICS, topic_path, GITHUB, BLOG, TELEGRAM

class ReorderTable(QTableWidget):
    def __init__(self,rows,cols):
        super().__init__(rows,cols)
        self.setDragEnabled(True); self.setAcceptDrops(True); self.setDropIndicatorShown(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    def dropEvent(self,event):
        source=self.currentRow(); target=self.indexAt(event.position().toPoint()).row()
        if source<0: return
        if target<0: target=self.rowCount()-1
        if source!=target:
            self.reorder(source,target)
        event.accept()

class Worker(QThread):
    result=Signal(str)
    def __init__(self,fn): super().__init__(); self.fn=fn
    def run(self):
        try:self.result.emit(self.fn())
        except Exception:self.result.emit('Request failed. Verify connection, credentials and permissions.')
class Window(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('TeleForge 1.0 | M4Mallu'); self.resize(1150,780); self.current=None; self.worker=None; self.edited=None; self.code_base=None
        self.folder=Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))/'projects'; self.folder.mkdir(parents=True,exist_ok=True)
        root=QWidget(); self.setCentralWidget(root); out=QVBoxLayout(root)
        header=QHBoxLayout(); out.addLayout(header)
        title=QLabel('TELEFORGE  /  BOT DEVELOPMENT STUDIO'); title.setObjectName('title'); header.addWidget(title); header.addStretch()
        self.button(header,'Help',self.show_help).setToolTip('Open illustrated tutorials (F1)')
        self.button(header,'About',self.show_about).setToolTip('About the developer and project')
        self.help_shortcut=QShortcut(QKeySequence('F1'),self); self.help_shortcut.activated.connect(lambda:self.safe(self.show_help))
        out.addWidget(QLabel('Build. Customize. Deploy.  |  Renjith Rajan • Alien Projects'))
        top=QHBoxLayout(); out.addLayout(top)
        self.projects=QComboBox(); top.addWidget(self.projects,1)
        for text,fn in [('New',self.new),('Open',self.open_project),('Save',self.save),('Duplicate',self.duplicate),('Delete',self.delete)]: self.button(top,text,fn)
        bar=QHBoxLayout(); out.addLayout(bar); self.template_label=QLabel(); bar.addWidget(self.template_label); bar.addStretch(); self.show_all=QCheckBox('Show all modules'); bar.addWidget(self.show_all); self.kind='Custom'; self.pages={}
        self.tabs=QTabWidget(); out.addWidget(self.tabs,1); self.show_all.toggled.connect(self.apply_tabs)
        l=self.tab('Project'); self.name=self.field(l,'Project name'); self.welcome=QPlainTextEdit(); l.addWidget(QLabel('Welcome message')); l.addWidget(self.welcome); self.users=self.field(l,'Authorized Telegram user IDs (comma separated; blank = public)'); self.database=QComboBox(); self.database.addItems(['SQLite','MongoDB']); l.addWidget(QLabel('Database')); l.addWidget(self.database); l.addStretch()
        l=self.tab('Menus & buttons'); self.menus=self.table(l,['Menu ID','Message'],[None,None]); self.buttons=self.table(l,['Menu ID','Row','Label','Action','Media type','Message / URL / target'],[None,None,None,['Send message','Open URL','Open submenu','Workflow'],['Text','Photo','Video','Document'],None]); l.addWidget(QLabel('Drag selected rows or use Move up/down; row numbers group buttons horizontally. Media: file ID or HTTPS URL. Main menu is defined in Project.'))
        l=self.tab('Quiz builder'); l.addWidget(QLabel('Enter a question, answers separated by |, correct answer number (1-based), optional image URL or file ID.')); self.quiztable=self.table(l,['Question','Options (| separated)','Correct answer #','Image (optional)'],[None,None,None,None]); self.button(l,'Import CSV question bank',self.import_quiz); l=self.tab('Quiz settings'); self.randomize=QCheckBox('Randomize question order'); l.addWidget(self.randomize); self.timer=QSpinBox(); self.timer.setRange(0,3600); self.timer.setSpecialValueText('No time limit'); l.addWidget(QLabel('Seconds per question (late answers count as incorrect)')); l.addWidget(self.timer); self.leaderboard=QCheckBox('Store best scores and show leaderboard (Telegram user IDs visible)'); l.addWidget(self.leaderboard)
        l=self.tab('Workflows'); l.addWidget(QLabel('Steps execute in table order within each workflow. If equals compares last text input and jumps to zero-based step index. Send supports {input}. Save stores last input.')); self.flows=self.table(l,['Workflow ID','Action','Value','Branch target'],[None,['Ask','Send','Save','If equals','Menu'],None,None]); l=self.tab('Auto replies'); self.replies=self.table(l,['Keyword','Response'],[None,None]); l.addWidget(QLabel('Auto replies use exact case-insensitive keywords.'))
        l=self.tab('File management'); l.addWidget(QLabel('Store Telegram file IDs, not binary files.'));  self.filemod=QCheckBox('File ID storage (photos, documents, videos)'); l.addWidget(self.filemod); l.addStretch(); l=self.tab('Source & destination'); l.addWidget(QLabel('Enable forwarding and enter distinct negative channel IDs. Bot must have access and posting permissions.')); self.forward=QCheckBox('Forward channel posts (authorized channels only)'); l.addWidget(self.forward); self.source=self.field(l,'Source channel ID'); self.dest=self.field(l,'Destination channel ID'); l.addStretch(); l=self.tab('Moderation rules'); self.mod=QCheckBox('Group keyword moderation (delete matching non-admin messages)'); l.addWidget(self.mod); self.group=self.field(l,'Group ID'); self.words=self.field(l,'Blocked keywords (comma separated)'); l.addStretch()
        l=self.tab('Preview'); self.preview=QVBoxLayout(); l.addLayout(self.preview); self.button(l,'Refresh main menu',lambda:self.refresh('main')); l.addStretch()
        l=self.tab('Code editor'); l.addWidget(QLabel('Generated bot.py. Custom edits are exported; regenerate to discard edits. Configuration is exported separately.')); self.editor=QPlainTextEdit(); self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap); l.addWidget(self.editor); self.button(l,'Generate / reset code',self.generate_code); self.button(l,'Check Python syntax',self.check_code)
        l=self.tab('Telegram test'); l.addWidget(QLabel('Checks bot identity and sends a test message via Telegram Bot API. Token is kept only in memory; stop other polling instances before running exported bot.')); self.token=self.field(l,'Bot token'); self.token.setEchoMode(QLineEdit.EchoMode.Password); self.chat=self.field(l,'Test chat ID (start the bot first)'); self.button(l,'Check bot identity',lambda:self.test(False)); self.button(l,'Send test message',lambda:self.test(True)); self.result=QLabel('Not tested'); self.result.setWordWrap(True); l.addWidget(self.result); l.addStretch()
        l=self.tab('Export & settings'); self.button(l,'Export Python ZIP',self.zip_export); self.button(l,'Export source folder',self.dir_export); self.button(l,'Check GitHub releases',self.updates); self.button(l,'Open GitHub releases page',lambda:__import__('webbrowser').open('https://github.com/m4mallu/TeleForge/releases'));  self.button(l,'Switch light / dark theme',self.theme); l.addWidget(QLabel('Deployment instructions are included in every export: Python, Docker and VPS. Release check requires a published M4Mallu/TeleForge repository.')); l.addStretch()
        self.dark=True; self.theme(force=True); self.load_config(template('Custom')); self.scan(); self.tabs.currentChanged.connect(lambda i:self.safe(lambda:self.refresh('main')) if self.tabs.tabText(i)=='Preview' else None)
    def open_help_topic(self, filename):
        path=topic_path(filename)
        if not path.is_file():
            QMessageBox.warning(self,'Help','This tutorial is missing. Reinstall TeleForge or restore the bundled help folder.\n'+str(path)); return
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            QMessageBox.warning(self,'Help','Could not open the PDF. Install a PDF reader or open this file manually:\n'+str(path))
    def show_help(self):
        dialog=QDialog(self); dialog.setWindowTitle('TeleForge Help & Tutorials'); dialog.resize(740,620)
        layout=QVBoxLayout(dialog)
        heading=QLabel('Help & Tutorials'); heading.setObjectName('title'); layout.addWidget(heading)
        intro=QLabel('Choose a topic and open its illustrated PDF. Tutorials are included locally and can be read offline. Your default PDF viewer or browser opens the selected file.'); intro.setWordWrap(True); layout.addWidget(intro)
        listing=QListWidget(); listing.setAlternatingRowColors(True); layout.addWidget(listing,1)
        description=QLabel(); description.setWordWrap(True); layout.addWidget(description)
        for filename,title,detail in TOPICS:
            item=QListWidgetItem(title); item.setData(Qt.ItemDataRole.UserRole,filename); item.setToolTip(detail); listing.addItem(item)
        def select(row):
            description.setText(TOPICS[row][2] if 0<=row<len(TOPICS) else '')
        def open_selected():
            item=listing.currentItem()
            if item: self.open_help_topic(item.data(Qt.ItemDataRole.UserRole))
        listing.currentRowChanged.connect(select); listing.itemDoubleClicked.connect(lambda item: self.open_help_topic(item.data(Qt.ItemDataRole.UserRole)))
        listing.setCurrentRow(0)
        buttons=QHBoxLayout(); layout.addLayout(buttons); buttons.addStretch()
        self.button(buttons,'Open PDF',open_selected); self.button(buttons,'Close',dialog.accept)
        dialog.exec()
    def show_about(self):
        dialog=QDialog(self); dialog.setWindowTitle('About TeleForge'); dialog.resize(490,410)
        layout=QVBoxLayout(dialog)
        image=QLabel(); image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix=QPixmap(str(Path(__file__).resolve().parent/'assets'/'teleforge.png'))
        if not pix.isNull(): image.setPixmap(pix.scaled(100,100,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)); layout.addWidget(image)
        heading=QLabel('TeleForge 1.0'); heading.setObjectName('title'); heading.setAlignment(Qt.AlignmentFlag.AlignCenter); layout.addWidget(heading)
        bio=QLabel('Open-source Telegram Bot Development Studio\nBuild. Customize. Deploy.\n\nDeveloped by Renjith Rajan\nM4Mallu | Alien Projects\nMIT License'); bio.setWordWrap(True); bio.setAlignment(Qt.AlignmentFlag.AlignCenter); layout.addWidget(bio)
        links=QLabel(f'<a href="{GITHUB}" style="color:#369cf2">GitHub: github.com/m4mallu</a><br><a href="{BLOG}" style="color:#369cf2">Blogger: space4renjith.blogspot.com</a><br><a href="{TELEGRAM}" style="color:#369cf2">Telegram: @Alienprojectsofficial</a>'); links.setOpenExternalLinks(True); links.setTextFormat(Qt.TextFormat.RichText); links.setAlignment(Qt.AlignmentFlag.AlignCenter); layout.addWidget(links)
        layout.addStretch(); self.button(layout,'Close',dialog.accept); dialog.exec()
    def button(self,l,t,fn):
        b=QPushButton(t); b.clicked.connect(lambda checked=False: self.safe(fn)); l.addWidget(b); return b
    def safe(self,fn):
        try:fn()
        except Exception as e: QMessageBox.warning(self,'TeleForge',str(e))
    def tab(self,name):
        w=QWidget(); l=QVBoxLayout(w); self.tabs.addTab(w,name); self.pages[name]=w; return l
    def apply_tabs(self,*args):
        selected=self.tabs.currentWidget(); allowed=visible_tabs(self.kind,self.show_all.isChecked()); self.tabs.blockSignals(True)
        for name,w in self.pages.items(): self.tabs.setTabVisible(self.tabs.indexOf(w),name in allowed)
        if selected is not None and selected in [self.pages[n] for n in allowed]: self.tabs.setCurrentWidget(selected)
        else: self.tabs.setCurrentWidget(self.pages['Project'])
        self.tabs.blockSignals(False); self.template_label.setText('Template: '+self.kind+' Bot'); self.show_all.setEnabled(self.kind!='Custom')
    def choose_template(self):
        dialog=QDialog(self); dialog.setWindowTitle('Choose bot template'); dialog.resize(690,350); layout=QVBoxLayout(dialog); layout.addWidget(QLabel('Choose the type of bot you want to build.')); grid=QGridLayout(); layout.addLayout(grid); result=[]
        descriptions={'Custom':'Build your own menus and workflows','Quiz':'Questions, answers and automatic scoring','File':'Record Telegram media file IDs','Forwarding':'Forward authorized channel posts','Moderation':'Delete messages matching group rules'}
        for i,kind in enumerate(TEMPLATES):
            b=QPushButton(kind+' Bot\n'+descriptions[kind]); b.setMinimumHeight(86); b.clicked.connect(lambda checked=False,k=kind:(result.append(k),dialog.accept())); grid.addWidget(b,i//2,i%2)
        cancel=QPushButton('Cancel'); cancel.clicked.connect(dialog.reject); layout.addWidget(cancel); dialog.exec(); return result[0] if result else None
    def field(self,l,label):
        l.addWidget(QLabel(label)); w=QLineEdit(); l.addWidget(w); return w
    def table(self,l,headers,choices):
        t=ReorderTable(0,len(headers)); t.reorder=lambda a,b:self.reorder(t,a,b); t.setHorizontalHeaderLabels(headers); t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows); t.setProperty('choices',choices); l.addWidget(t,1); row=QHBoxLayout(); l.addLayout(row)
        self.button(row,'Add row',lambda:self.add(t,['']*t.columnCount())); self.button(row,'Remove',lambda:[t.removeRow(i) for i in sorted({x.row() for x in t.selectedIndexes()},reverse=True)]); self.button(row,'Move up',lambda:self.move(t,-1)); self.button(row,'Move down',lambda:self.move(t,1)); return t
    def add(self,t,vals):
        i=t.rowCount(); t.insertRow(i)
        for j,(v,opts) in enumerate(zip(vals,t.property('choices'))):
            if opts:
                w=QComboBox(); w.addItems(opts); w.setCurrentText(str(v)); t.setCellWidget(i,j,w)
            else:t.setItem(i,j,QTableWidgetItem(str(v)))
    def rows(self,t):return [[t.cellWidget(i,j).currentText() if t.cellWidget(i,j) else t.item(i,j).text() if t.item(i,j) else '' for j in range(t.columnCount())] for i in range(t.rowCount())]
    def fill(self,t,rows):
        t.setRowCount(0)
        for row in rows:self.add(t,row)
    def reorder(self,t,i,j):
        a=self.rows(t); a.insert(j,a.pop(i)); self.fill(t,a); t.selectRow(j)
    def move(self,t,d):
        i=t.currentRow(); j=i+d; a=self.rows(t)
        if i>=0 and 0<=j<len(a):a[i],a[j]=a[j],a[i]; self.fill(t,a); t.selectRow(j)
    def config(self):
        c=defaults(self.name.text().strip()); c['template']=self.kind; c.update(welcome=self.welcome.toPlainText(),allowed_users=[int(x) for x in self.users.text().split(',') if x.strip()],database=self.database.currentText(),files=self.filemod.isChecked()); c['menus'].update(dict(self.rows(self.menus)))
        c['buttons']=[dict(menu=m or 'main',row=int(r or i),label=l,action=a,kind=k,value=v) for i,(m,r,l,a,k,v) in enumerate(self.rows(self.buttons))]; c['replies']=[dict(keyword=k,response=v) for k,v in self.rows(self.replies)]
        for n,a,v,t in self.rows(self.flows):c['flows'].setdefault(n,[]).append(dict(action=a,value=v,target=t))
        c['quiz']=dict(questions=[dict(question=q,options=[o.strip() for o in opts.split('|')],correct=int(a)-1,image=img.strip()) for q,opts,a,img in self.rows(self.quiztable)],randomize=self.randomize.isChecked(),timer=self.timer.value(),leaderboard=self.leaderboard.isChecked())
        c['forwarding']=dict(enabled=self.forward.isChecked(),source=int(self.source.text() or 0),destination=int(self.dest.text() or 0)); c['moderation']=dict(enabled=self.mod.isChecked(),chat=int(self.group.text() or 0),words=[w.strip() for w in self.words.text().split(',') if w.strip()]); return validate(c)
    def load_config(self,c):
        c=normalize(c); self.kind=c['template']; self.name.setText(c['name']); self.welcome.setPlainText(c['welcome']); self.users.setText(','.join(map(str,c['allowed_users']))); self.database.setCurrentText(c['database']); self.fill(self.menus,[(n,v) for n,v in c['menus'].items() if n!='main']); self.fill(self.buttons,[[b[k] for k in ['menu','row','label','action','kind','value']] for b in c['buttons']]); self.fill(self.replies,[[r['keyword'],r['response']] for r in c['replies']]); self.fill(self.flows,[[n,s['action'],s['value'],s.get('target','')] for n,ss in c['flows'].items() for s in ss]); self.filemod.setChecked(c['files']); f=c['forwarding']; self.forward.setChecked(f['enabled']); self.source.setText(str(f['source'] or '')); self.dest.setText(str(f['destination'] or '')); m=c['moderation']; self.mod.setChecked(m['enabled']); self.group.setText(str(m['chat'] or '')); self.words.setText(','.join(m['words'])); self.editor.clear()
        q=c['quiz']; self.fill(self.quiztable,[[x['question'],' | '.join(x['options']),x['correct']+1,x.get('image','')] for x in q['questions']]); self.randomize.setChecked(q['randomize']); self.timer.setValue(q['timer']); self.leaderboard.setChecked(q['leaderboard']); extras=(bool(q['questions']) and self.kind!='Quiz') or (c['files'] and self.kind!='File') or (f['enabled'] and self.kind!='Forwarding') or (m['enabled'] and self.kind!='Moderation'); self.show_all.setChecked(bool(extras and self.kind!='Custom')); self.apply_tabs(); self.tabs.setCurrentWidget(self.pages['Project'])
    def import_quiz(self):
        p,_=QFileDialog.getOpenFileName(self,'Import question bank','','CSV (*.csv)')
        if not p:return
        with open(p,encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f); rows=[[r['question'],r['options'],r['correct'],r.get('image','')] for r in reader]
        c=defaults(); c['quiz']['questions']=[dict(question=q,options=[o.strip() for o in opts.split('|')],correct=int(a)-1,image=img) for q,opts,a,img in rows]; validate(c)
        if self.confirm('Replace quiz question bank with '+str(len(rows))+' questions?'):self.fill(self.quiztable,rows)
    def scan(self):self.projects.clear(); self.projects.addItems(sorted(p.stem for p in self.folder.glob('*.json')))
    def confirm(self,msg):return QMessageBox.question(self,'Confirm',msg)==QMessageBox.StandardButton.Yes
    def new(self):
        if not self.confirm('Discard unsaved changes and create a new project?'):return
        kind=self.choose_template()
        if kind:self.current=None;self.load_config(template(kind))
    def open_project(self):
        if not self.projects.currentText() or not self.confirm('Open selected project and discard unsaved changes?'):return
        p=self.folder/(self.projects.currentText()+'.json'); c=json.loads(p.read_text(encoding='utf-8')); self.load_config(validate(c)); self.editor.setPlainText(c.get('_custom_code','')); self.current=p
    def save(self):
        c=self.config(); p=self.folder/(c['name']+'.json');
        if p.exists() and p!=self.current and not self.confirm('Overwrite existing project?'):return
        if self.editor.toPlainText():ast.parse(self.editor.toPlainText()); c['_custom_code']=self.editor.toPlainText()
        p.write_text(json.dumps(c,indent=2,ensure_ascii=False),encoding='utf-8'); self.current=p; self.scan(); self.projects.setCurrentText(p.stem); self.statusBar().showMessage('Saved '+p.name)
    def duplicate(self):
        n,ok=QInputDialog.getText(self,'Duplicate','New project name',text=self.name.text()+'_copy');
        if ok:self.name.setText(n);self.current=None;self.save()
    def delete(self):
        n=self.projects.currentText();
        if n and self.confirm('Permanently delete saved project '+n+'?'):
            p=self.folder/(n+'.json'); p.unlink(); self.scan(); self.current=None
    def refresh(self,name):
        while self.preview.count():
            w=self.preview.takeAt(0).widget();
            if w:w.deleteLater()
        c=self.config(); w=QLabel(c['menus'][name]); w.setWordWrap(True); self.preview.addWidget(w)
        for b in sorted(c['buttons'],key=lambda x:x['row']):
            if b['menu']==name:self.button(self.preview,b['label'],lambda b=b:self.refresh(b['value']) if b['action']=='Open submenu' else QMessageBox.information(self,b['action'],b['value']))
        if name=='main' and c['quiz']['questions']:self.button(self.preview,'Start Quiz',self.preview_quiz)
        if name!='main':self.button(self.preview,'Back',lambda:self.refresh('main'))
    def preview_quiz(self):
        from quiz_engine import begin,answer,advance
        settings=self.config()['quiz']; state=begin(settings)
        def clear():
            while self.preview.count():
                w=self.preview.takeAt(0).widget()
                if w:w.deleteLater()
        def show():
            clear(); i=state['index']
            if i==len(state['order']):
                self.preview.addWidget(QLabel(f"Quiz completed! Score: {state['score']}/{i} ({state['score']/i:.0%})")); self.button(self.preview,'Play again',self.preview_quiz); self.button(self.preview,'Finish / Main menu',lambda:self.refresh('main')); return
            x=settings['questions'][state['order'][i]]; self.preview.addWidget(QLabel(f"Question {i+1}/{len(state['order'])}: {x['question']}"))
            if settings['timer']:self.preview.addWidget(QLabel(f"Time limit: {settings['timer']} seconds"))
            if x.get('image'):self.preview.addWidget(QLabel('Image: '+x['image']))
            for j,o in enumerate(x['options']):self.button(self.preview,o,lambda j=j:choose(j))
        def choose(j):
            result=answer(settings,state,j)
            if result is None:return
            clear(); self.preview.addWidget(QLabel(result)); self.button(self.preview,'Next / Results',lambda:(advance(settings,state),show()))
        show()
    def generate_code(self):
        if self.editor.toPlainText() and not self.confirm('Replace current editor content?'):return
        self.editor.setPlainText(files(self.config())['bot.py'])
    def check_code(self):ast.parse(self.editor.toPlainText()); QMessageBox.information(self,'Syntax','Python syntax valid (not a runtime test).')
    def code(self):return self.editor.toPlainText() or None
    def zip_export(self):
        c=self.config(); p,_=QFileDialog.getSaveFileName(self,'Export',c['name']+'.zip','ZIP (*.zip)');
        if p:export(c,p,self.code()); self.statusBar().showMessage('Exported '+p)
    def dir_export(self):
        c=self.config(); fs=files(c,self.code()); p=QFileDialog.getExistingDirectory(self,'Select parent folder');
        if p:
            dest=Path(p)/c['name']; dest.mkdir(exist_ok=False)
            for n,v in fs.items():
                target=dest/n; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(v,encoding='utf-8')
            self.statusBar().showMessage('Exported '+str(dest))
    def run_worker(self,fn):
        if self.worker and self.worker.isRunning():return
        self.worker=Worker(fn); self.worker.result.connect(self.result.setText); self.worker.result.connect(lambda t: self.statusBar().showMessage(t)); self.worker.start()
    def test(self,send):
        token=self.token.text().strip(); chat=self.chat.text().strip();
        if not re.fullmatch(r'\d+:[A-Za-z0-9_-]+',token):raise ValueError('Invalid token format')
        if send and not re.fullmatch(r'-?\d+',chat):raise ValueError('Enter numeric chat ID')
        def fn():
            endpoint='sendMessage' if send else 'getMe'; data=json.dumps({'chat_id':int(chat),'text':'TeleForge connection test successful.'}).encode() if send else b'{}'; req=urllib.request.Request('https://api.telegram.org/bot'+token+'/'+endpoint,data=data,headers={'Content-Type':'application/json'}); obj=json.load(urllib.request.urlopen(req,timeout=15)); return ('Test message sent.' if send else 'Connected: @'+obj['result']['username']) if obj['ok'] else 'Telegram rejected request.'
        self.run_worker(fn)
    def updates(self):
        def fn():
            req=urllib.request.Request('https://api.github.com/repos/m4mallu/TeleForge/releases/latest',headers={'User-Agent':'TeleForge'}); x=json.load(urllib.request.urlopen(req,timeout=15)); return 'Latest published release: '+x['tag_name']+' (installed: 1.0.0)'
        self.run_worker(fn)
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():event.ignore(); QMessageBox.information(self,'TeleForge','Network request is still running.'); return
        event.accept()
    def theme(self,force=False):
        if not force:self.dark=not self.dark
        self.setStyleSheet('QWidget{background:#101827;color:#e5edf8;font-size:14px;} QLineEdit,QPlainTextEdit,QTableWidget,QComboBox{background:#1b293d;border:1px solid #3b4b63;} QPushButton{background:#245b9c;padding:8px;border-radius:4px;} QHeaderView::section,QTabBar::tab{background:#26354c;padding:8px;} QTabBar::tab:selected{background:#245b9c;} QLabel#title{font-size:24px;font-weight:bold;color:#61bafa;}' if self.dark else 'QLabel#title{font-size:24px;font-weight:bold;color:#245b9c;} QPushButton{padding:8px;}')
if __name__=='__main__':
    if sys.platform == 'win32':
        import ctypes
        # Match the Start menu and desktop shortcuts for Windows taskbar grouping.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('TeleForge.M4Mallu')
    app=QApplication(sys.argv)
    app.setApplicationName('TeleForge')
    app.setApplicationVersion('1.0.0')
    app.setOrganizationName('M4Mallu')
    icon=QIcon(str(Path(__file__).resolve().parent / 'assets' / 'teleforge.ico'))
    app.setWindowIcon(icon)
    w=Window()
    w.setWindowIcon(icon)
    w.show()
    sys.exit(app.exec())
