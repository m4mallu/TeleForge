import json,re,zipfile,ast,copy
from pathlib import Path
from urllib.parse import urlsplit

def defaults(name='MyTelegramBot'):
    return dict(template='Custom',name=name,welcome='Welcome! Choose an option.',allowed_users=[],buttons=[],replies=[],menus={'main':'Welcome! Choose an option.'},flows={},database='SQLite',quiz={'questions':[],'randomize':False,'timer':0,'leaderboard':False},files=False,forwarding={'enabled':False,'source':0,'destination':0},moderation={'enabled':False,'chat':0,'words':[]})
TEMPLATES = ('Custom','File','Quiz','Forwarding','Moderation')

def infer_template(c):
    if c.get('template') in TEMPLATES: return c['template']
    active = [kind for kind, enabled in [('File',c.get('files')),('Quiz',c.get('quiz',{}).get('questions')),('Forwarding',c.get('forwarding',{}).get('enabled')),('Moderation',c.get('moderation',{}).get('enabled'))] if enabled]
    if len(active)==1: return active[0]
    if active: return 'Custom'
    return next((kind for kind in TEMPLATES if c.get('name')==kind+'Bot'), 'Custom')

def visible_tabs(kind, show_all=False):
    common=['Project','Menus & buttons','Auto replies','Workflows']
    specific={'Quiz':['Quiz builder','Quiz settings'],'File':['File management'],'Forwarding':['Source & destination'],'Moderation':['Moderation rules']}
    extra=[tab for tabs in specific.values() for tab in tabs] if show_all or kind=='Custom' else specific.get(kind,[])
    return common+extra+['Preview','Code editor','Telegram test','Export & settings']

def normalize(c):
    d=defaults(); d.update({k:copy.deepcopy(v) for k,v in c.items() if k in d}); d['template']=infer_template(c); d['menus']['main']=d['welcome']; d['quiz']={**defaults()['quiz'],**d['quiz']}
    for i,b in enumerate(d['buttons']):
        b.setdefault('menu','main'); b.setdefault('row',i); b.setdefault('kind','Text')
    return d

def validate(c):
    c=normalize(c)
    def check(ok,msg):
        if not ok: raise ValueError(msg)
    check(bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',c['name'])) and c['name'].upper() not in {'CON','PRN','AUX','NUL',*[f'{p}{i}' for p in ['COM','LPT'] for i in range(1,10)]},'Invalid project name')
    check(c['database'] in ['SQLite','MongoDB'],'Invalid database')
    check(all(type(x) is int and x>0 for x in c['allowed_users']),'Invalid authorized IDs')
    check(len(c['buttons'])<=100,'Maximum 100 buttons')
    for name,msg in c['menus'].items(): check(bool(name.strip()) and 0<len(msg.strip())<=4096,'Invalid menu')
    counts={}
    for b in c['buttons']:
        check(b['menu'] in c['menus'] and type(b['row']) is int and b['row']>=0,'Invalid menu or row')
        k=(b['menu'],b['row']); counts[k]=counts.get(k,0)+1; check(counts[k]<=8,'Maximum 8 buttons per row')
        check(0<len(b['label'].strip())<=64 and bool(b['value'].strip()),'Button needs label and value')
        a,v=b['action'],b['value']; check(a in ['Open URL','Send message','Open submenu','Workflow','Quiz'],'Invalid action')
        if a=='Open URL': u=urlsplit(v); check(u.scheme in ['http','https'] and bool(u.hostname),'Invalid URL')
        if a=='Open submenu': check(v in c['menus'],'Unknown submenu: '+v)
        if a=='Workflow': check(v in c['flows'],'Unknown workflow: '+v)
        if a in ['Quiz','Send message']: check(b['kind'] in ['Text','Photo','Video','Document'] and len(v)<=4096,'Invalid message')
    q=c['quiz']; check(type(q['timer']) is int and 0<=q['timer']<=3600,'Quiz timer must be 0–3600 seconds'); check(type(q['randomize']) is bool and type(q['leaderboard']) is bool,'Invalid quiz settings'); check(len(q['questions'])<=10000,'Maximum 10000 questions')
    for x in q['questions']:
        check(0<len(x['question'].strip())<=3000 and 2<=len(x['options'])<=8 and all(0<len(o.strip())<=64 for o in x['options']) and len(set(x['options']))==len(x['options']) and type(x['correct']) is int and 0<=x['correct']<len(x['options']),'Invalid quiz question or answer')
        check(not x.get('image') or len(x['image'])<=1024,'Invalid quiz image')
    for r in c['replies']: check(bool(r['keyword'].strip()) and 0<len(r['response'].strip())<=4096,'Invalid reply')
    for n,steps in c['flows'].items():
        check(bool(n.strip()) and 0<len(steps)<=100,'Invalid workflow')
        for i,s in enumerate(steps):
            a=s['action']; v=s['value']; check(a in ['Ask','Send','Save','If equals','Menu'] and 0<len(v)<=4096,'Invalid workflow step')
            if a=='If equals': check(i<int(s['target'])<len(steps),'Branch must point to a later step (zero-based)')
            if a=='Menu': check(v in c['menus'],'Unknown workflow menu')
    f=c['forwarding']; check(not f['enabled'] or (type(f['source']) is int and type(f['destination']) is int and f['source']<0 and f['destination']<0 and f['source']!=f['destination']),'Forwarding requires different negative chat IDs')
    m=c['moderation']; check(not m['enabled'] or (type(m['chat']) is int and m['chat']<0 and bool(m['words']) and all(w.strip() for w in m['words'])),'Moderation requires a group ID and keywords')
    return c

def template(kind):
    c=defaults(kind.replace(' ','')+'Bot'); c['template']=kind
    def button(label,action,value,row=0): return dict(label=label,action=action,value=value,menu='main',row=row,kind='Text')
    if kind=='File': c['files']=True; c['welcome']='Send a photo, video or document to save its Telegram file ID.'
    elif kind=='Quiz':
        c['welcome']='Welcome to the quiz! Select Start Quiz.'; c['quiz']['questions']=[dict(question='What is 2 + 2?',options=['3','4','5'],correct=1,image=''),dict(question='Which planet is known as the Red Planet?',options=['Earth','Mars','Venus'],correct=1,image='')]
    elif kind=='Forwarding': c['welcome']='Configure source and destination channel IDs in Source & destination.'
    elif kind=='Moderation': c['welcome']='Configure group ID and moderation keywords in Moderation rules.'
    else: c['buttons']=[button('About','Send message','Made with TeleForge')]
    return normalize(c)

def files(c,code=None):
    c=validate(c); custom=code is not None; code=code if code is not None else Path(__file__).with_name('runtime.py').read_text(encoding='utf-8'); ast.parse(code)
    req='aiogram>=3.13,<4\npython-dotenv>=1,<2\n'+('pymongo>=4.13,<5\n' if c['database']=='MongoDB' else '')
    result={'bot.py':code,'config.json':json.dumps(c,ensure_ascii=False,indent=2),'requirements.txt':req,'.env.example':'BOT_TOKEN=\n'+('MONGO_URI=\n' if c['database']=='MongoDB' else ''),'.gitignore':'.env\n.env.*\n!.env.example\n!.env.template\ndata/\n.venv/\nvenv/\n__pycache__/\n*.py[cod]\n*.db\n*.db-*\n*.sqlite*\n*.session*\n*.log\n*.pem\n*.key\ncredentials.json\nsecrets.json\nsecrets/\n','.dockerignore':'.env\n.env.*\ndata\n.venv\nvenv\n__pycache__\n.git\n*.db*\n*.sqlite*\n*.session*\n*.log\n*.pem\n*.key\ncredentials.json\nsecrets.json\nsecrets\n','Dockerfile':'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY . .\nRUN mkdir data && chown 65534:65534 data\nUSER 65534:65534\nCMD ["python","bot.py"]\n','compose.yaml':'services:\n  bot:\n    build: .\n    env_file: .env\n    restart: unless-stopped\n    volumes:\n      - bot_data:/app/data\nvolumes:\n  bot_data:\n','README.md':f'# {c["name"]}\n\nGenerated by TeleForge. Copy `.env.example` to `.env`, set BOT_TOKEN from @BotFather and MONGO_URI if selected. Never publish secrets. Review config.json and any custom code for private chat IDs, user IDs and sensitive information before sharing.\n\nPython 3.12: `python -m pip install -r requirements.txt`, then `python bot.py`.\n\nDocker/VPS: install Docker and Compose, upload source, configure .env and run `docker compose up -d --build`. Stop other polling instances first.\n\nSend /start. Empty allowlist means public. Media values are Telegram file IDs or supported HTTPS URLs. Forwarding requires bot access and destination posting rights; protected content is not forwarded. Moderation needs delete rights and group message visibility. File module stores IDs, not binary copies. SQLite persists in data; MongoDB requires an existing accessible server.\n'}
    if c['quiz']['questions'] or custom:
        result['quiz_engine.py']=Path(__file__).with_name('quiz_engine.py').read_text(encoding='utf-8')
    return result
def export(c,path,code=None):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,v in files(c,code).items(): z.writestr(c['name']+'/'+n,v)
