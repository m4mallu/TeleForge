"""Standalone generated bot runtime."""
import asyncio, json, os, logging, re, sqlite3, time
from pathlib import Path
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parent
load_dotenv(ROOT/'.env')
C=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
r=Router(); states={}; last={}; db=None
Q=C.get("quiz", {"questions":[]}); quizzes={}; quiz_serial=0
if Q["questions"]:
    from quiz_engine import begin as quiz_begin, answer as quiz_answer, advance as quiz_advance

def allowed(u): return u is not None and (not C['allowed_users'] or u.id in C['allowed_users'])
def key(m): return (m.chat.id,m.from_user.id)
def keyboard(menu):
    rows={}
    for i,b in enumerate(C['buttons']):
        if b['menu']!=menu: continue
        btn=InlineKeyboardButton(text=b['label'],url=b['value']) if b['action']=='Open URL' else InlineKeyboardButton(text=b['label'],callback_data=f'b:{i}')
        rows.setdefault(b['row'],[]).append(btn)
    result=[rows[k] for k in sorted(rows)]
    if menu=='main' and Q['questions']:
        result.append([InlineKeyboardButton(text='Start Quiz',callback_data='quiz:start')])
        if Q['leaderboard']: result.append([InlineKeyboardButton(text='Leaderboard',callback_data='quiz:board')])
    if menu!='main': result.append([InlineKeyboardButton(text='Back to main',callback_data='home')])
    return InlineKeyboardMarkup(inline_keyboard=result) if result else None
async def menu(m, name='main'):
    await m.answer(C['menus'][name],reply_markup=keyboard(name))
async def send(m,kind,value):
    if kind=='Text': await m.answer(value)
    else: await getattr(m,'answer_'+{'Photo':'photo','Video':'video','Document':'document'}[kind])(**{kind.lower():value})
async def store(uid, name, value):
    if C['database']=='MongoDB': await db.records.insert_one({'user_id':uid,'name':name,'value':value,'timestamp':time.time()})
    else:
        def write():
            with sqlite3.connect(ROOT/'data'/'bot.db') as con:
                con.execute('CREATE TABLE IF NOT EXISTS records(user_id INTEGER,name TEXT,value TEXT,timestamp REAL)'); con.execute('INSERT INTO records VALUES(?,?,?,?)',(uid,name,value,time.time()))
        await asyncio.to_thread(write)
async def advance(m, flow, index, value=''):
    steps=C['flows'][flow]; k=key(m)
    for _ in range(100):
        if index>=len(steps): states.pop(k,None); return
        s=steps[index]; op=s['action']; arg=s['value']
        if op=='Ask': states[k]=(flow,index+1,value); await m.answer(arg); return
        if op=='Send': await m.answer(arg.replace('{input}',value)[:4096])
        elif op=='Save': await store(m.from_user.id,arg,value)
        elif op=='If equals':
            index=int(s['target']) if value.casefold()==arg.casefold() else index+1; continue
        elif op=='Menu': states.pop(k,None); await menu(m,arg); return
        index+=1
    states.pop(k,None); await m.answer('Workflow step limit reached.')
@r.message(CommandStart())
async def start(m):
    if not allowed(m.from_user): return await m.answer('Access denied.')
    states.pop(key(m),None); quizzes.pop(key(m),None); await menu(m)
@r.callback_query()
async def callback(q):
    if not allowed(q.from_user): return await q.answer('Access denied.',show_alert=True)
    if not isinstance(q.message,Message): return await q.answer()
    now=time.monotonic()
    if now-last.get(q.from_user.id,0)<0.4: return await q.answer('Please wait.')
    last[q.from_user.id]=now; await q.answer(); m=q.message
    if (q.data or '').startswith('quiz:') and Q['questions']:
        return await handle_quiz(q,m.model_copy(update={'from_user':q.from_user}))
    if q.data=='home':
        quizzes.pop((m.chat.id,q.from_user.id),None)
        states.pop((m.chat.id,q.from_user.id),None); return await menu(m)
    if not re.fullmatch(r'b:\d+',q.data or ''): return
    i=int(q.data[2:]);
    if i>=len(C['buttons']): return
    b=C['buttons'][i]; a=b['action']; v=b['value']
    # Callback message belongs to bot; replace sender for workflow/user tracking.
    m=m.model_copy(update={'from_user':q.from_user})
    if a=='Open submenu': await menu(m,v)
    elif a=='Workflow': await advance(m,v,0)
    elif a=='Quiz': await m.answer(v)
    elif a=='Send message': await send(m,b['kind'],v)
async def show_quiz(m,s):
    i=s['index']; x=Q['questions'][s['order'][i]]; prefix=f"quiz:{s['serial']}:{i}:"
    text=f"Question {i+1}/{len(s['order'])}\n{x['question']}"
    if Q['timer']: text+=f"\nTime limit: {Q['timer']} seconds"
    if x.get('image'): await m.answer_photo(x['image'])
    await m.answer(text,reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=o,callback_data=prefix+str(j))] for j,o in enumerate(x['options'])]))
async def handle_quiz(q,m):
    global quiz_serial
    k=key(m); data=q.data
    if data=='quiz:start':
        quiz_serial+=1; s=quiz_begin(Q); s['serial']=quiz_serial; quizzes[k]=s; return await show_quiz(m,s)
    if data=='quiz:board' and Q['leaderboard']:
        rows=await quiz_board(); return await m.answer('Leaderboard (best scores)\n'+('\n'.join(f'{i+1}. User {uid}: {score}' for i,(uid,score) in enumerate(rows)) or 'No completed quizzes yet.'))
    s=quizzes.get(k)
    if not s: return
    prefix=f"quiz:{s['serial']}:{s['index']}:"
    if not data.startswith(prefix): return
    action=data[len(prefix):]
    if action=='next':
        if not quiz_advance(Q,s): return
        if s['index']==len(s['order']):
            quizzes.pop(k,None); total=len(s['order']); score=s['score']
            if Q['leaderboard']: await store(m.from_user.id,'quiz_score',str(score))
            return await m.answer(f'Quiz completed!\nScore: {score}/{total} ({score/total:.0%})',reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Play again',callback_data='quiz:start')],[InlineKeyboardButton(text='Finish / Main menu',callback_data='home')]]))
        return await show_quiz(m,s)
    if not action.isdigit(): return
    feedback=quiz_answer(Q,s,int(action))
    if feedback is None: return
    await m.answer(feedback,reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='View results' if s['index']+1==len(s['order']) else 'Next question',callback_data=prefix+'next')]]))
async def quiz_board():
    if C['database']=='MongoDB':
        rows=await db.records.aggregate([{'$match':{'name':'quiz_score'}},{'$group':{'_id':'$user_id','score':{'$max':{'$toInt':'$value'}}}},{'$sort':{'score':-1}},{'$limit':10}]); return [(r['_id'],r['score']) async for r in rows]
    def read():
        with sqlite3.connect(ROOT/'data'/'bot.db') as con:
            con.execute('CREATE TABLE IF NOT EXISTS records(user_id INTEGER,name TEXT,value TEXT,timestamp REAL)'); return con.execute("SELECT user_id,MAX(CAST(value AS INTEGER)) AS score FROM records WHERE name='quiz_score' GROUP BY user_id ORDER BY score DESC LIMIT 10").fetchall()
    return await asyncio.to_thread(read)

@r.channel_post()
async def forward(m):
    f=C['forwarding']
    if f['enabled'] and m.chat.id==f['source'] and not m.has_protected_content:
        try: await m.forward(f['destination'])
        except (TelegramBadRequest,TelegramForbiddenError): logging.warning('Forward denied by Telegram')
@r.message()
async def receive(m):
    if C['moderation']['enabled'] and m.chat.type in ('group','supergroup') and m.chat.id==C['moderation']['chat'] and m.text:
        if any(w.casefold() in m.text.casefold() for w in C['moderation']['words']):
            member=await m.bot.get_chat_member(m.chat.id,m.from_user.id)
            if member.status not in ('administrator','creator'):
                try: await m.delete()
                except (TelegramBadRequest,TelegramForbiddenError): logging.warning('Moderation denied')
            return
    if not allowed(m.from_user): return
    k=key(m)
    if k in states and m.text:
        f,i,_=states[k]; return await advance(m,f,i,m.text)
    if C['files'] and (m.document or m.photo or m.video):
        obj=m.document or m.video or m.photo[-1]; await store(m.from_user.id,'file_id',obj.file_id); return await m.answer('Saved file ID: '+obj.file_id)
    if m.text:
        for rule in C['replies']:
            if m.text.casefold()==rule['keyword'].casefold(): return await m.answer(rule['response'])
async def main():
    global db
    token=os.getenv('BOT_TOKEN');
    if not token: raise RuntimeError('Set BOT_TOKEN in .env')
    if C['database']=='MongoDB':
        from pymongo import AsyncMongoClient
        uri=os.getenv('MONGO_URI');
        if not uri: raise RuntimeError('Set MONGO_URI')
        client=AsyncMongoClient(uri); db=client['teleforge']; await client.admin.command('ping')
    else: (ROOT/'data').mkdir(exist_ok=True)
    dp=Dispatcher(); dp.include_router(r)
    try:
        async with Bot(token) as bot: await dp.start_polling(bot)
    finally:
        if C['database']=='MongoDB': await client.close()
if __name__=='__main__': asyncio.run(main())
