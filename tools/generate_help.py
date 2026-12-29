"""Regenerate bundled illustrated PDFs. Optional authoring dependency: reportlab.
Run from any directory: python tools/generate_help.py
All screens are source-based illustrations, not screenshots of Windows.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.utils import simpleSplit

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'teleforge'/'help'
OUT.mkdir(exist_ok=True)
W,H=A4
NAVY='#101827'; PANEL='#1b293d'; BLUE='#245b9c'; CYAN='#61bafa'; WHITE='#e5edf8'; MUTED='#aabbd1'; INK='#14243b'; TEAL='#087e86'; LIGHT='#eef4fa'
# Each page is (title, subtitle, screen, steps, note).
# Screen types: fields, table, choices, chat, code. All captions and controls follow main.py.
def fields(tab, rows, buttons=()): return ('fields',tab,rows,buttons)
def table(tab, headers, rows, buttons=('Add row','Remove','Move up','Move down')): return ('table',tab,(headers,rows),buttons)
def chat(title, blocks, buttons): return ('chat',title,blocks,buttons)
def code(tab, lines, buttons=()): return ('code',tab,lines,buttons)
def choices(tab, rows, buttons=()): return ('choices',tab,rows,buttons)
DOCS={
'getting-started.pdf': [
('Choose a bot template','Start here | no coding required',choices('Choose bot template',[('Custom Bot','Menus and workflows'),('File Bot','Record Telegram media file IDs'),('Quiz Bot','Questions and automatic scoring'),('Forwarding Bot','Forward authorized channel posts'),('Moderation Bot','Delete messages matching group rules')],['Cancel']),[
('Create a project','Launch TeleForge, click New, then confirm that unsaved changes may be discarded. Select the template that best matches your idea.'),('Understand the tabs','The template shows relevant specialist tabs plus the common design, preview, testing and export tabs. Custom displays all modules.'),('Reveal extra tools','Use Show all modules to access other modules without changing your selected template. Hiding a tab does not disable its configured features.'),('Open help anytime','Click Help at the top right or press F1. About opens the developer information and website links.')], 'You can start with any template and combine supported modules. There is no need to create a new Telegram account.'),
('Set up and save a project','Project tab | names, access and storage',fields('Project',[('Project name','DemoBot'),('Welcome message','Welcome! Choose an option.'),('Authorized Telegram user IDs (comma separated; blank = public)',''),('Database','SQLite')],['Save']),[
('Choose a valid name','Use letters, numbers, underscores or hyphens, starting with a letter or number. Do not use spaces. Set your welcome message here; it defines the main menu.'),('Choose who can use the bot','Leave authorized IDs blank for public access or enter comma-separated positive numeric Telegram user IDs for a private bot. Do not use usernames.'),('Select storage','SQLite is the simplest option. MongoDB requires an existing server and its connection URI when running the exported bot.'),('Manage saved projects','Save stores the design locally. Select a saved project from the top list and click Open. Duplicate asks for a new name; Delete permanently removes the selected saved project after confirmation.')], 'Save before switching projects. The Telegram token is not saved with your project. A project is separate from an exported bot.'),
],
'menus-buttons.pdf':[
('Build your first custom menu','Custom template | create a submenu',table('Menus & buttons',['Menu ID','Message'],[['info','Welcome to my information page.']]),[
('Create a Custom project','Click New > Custom. In Project, set the name to InfoBot and welcome to Welcome! Choose a button.'),('Add a submenu','Open Menus & buttons. In the first table click Add row. Set Menu ID to info and Message to Welcome to my information page.'),('Plan the main screen','The main menu already comes from your welcome message. Do not create a duplicate main entry. Every extra menu needs a unique ID and nonempty message.'),('Edit a table','Double-click a text cell to edit; use the dropdowns for actions and media types. Remove selected rows or use Move up/down to reorder them.')], 'A submenu is a named screen. A button with Open submenu points to its exact menu ID.'),
('Add buttons and actions','Menus & buttons | second table',table('Menus & buttons',['Menu ID','Row','Label','Action','Media type','Message / URL / target'],[['main','0','About','Open submenu','Text','info'],['main','0','Website','Open URL','Text','https://example.com'],['info','0','Contact','Send message','Text','Contact our team.']]),[
('Enter the button rows','In the second table, replace the default About row and add the two additional rows shown. A matching row number places buttons next to each other in the exported Telegram interface.'),('Choose a button action','Send message sends text or selected media; Open URL opens an HTTP(S) website; Open submenu opens a named menu; Workflow runs a named workflow.'),('Add media if desired','For Send message, choose Photo, Video or Document and enter a Telegram file ID or a supported HTTPS URL. Local file upload is not supported.'),('Preview your design','Go to Preview and click Refresh main menu. About opens the info submenu. Back returns to main. URL and message actions display their configured values in preview.')], 'Maximum 100 configured buttons, eight per row. The real Telegram bot adds Back to main in submenus. Preview shows buttons vertically even when exported rows are grouped.'),
],
'quiz-builder.pdf':[
('Create a two-question quiz','Quiz template | automatic buttons and scoring',table('Quiz builder',['Question','Options (| separated)','Correct answer #','Image (optional)'],[['Which planet is known as the Red Planet?','Earth | Mars | Venus | Jupiter','2',''],['How many sides does a triangle have?','2 | 3 | 4 | 5','2','']],['Add row','Remove','Move up','Move down','Import CSV question bank']),[
('Set the welcome message','Click New > Quiz. In Project, name the bot GeneralQuizBot and enter Welcome to the general knowledge quiz! Select Start Quiz.'),('Edit the questions','Open Quiz builder. Replace the sample questions using the table above. Separate answers with | and enter the correct answer number starting at 1.'),('Add images (optional)','Enter a Telegram photo file ID or HTTPS photo URL in the Image column. The actual bot sends the photo before the question; preview displays its reference.'),('Import a larger question bank','Use Import CSV question bank. CSV headers are question,options,correct,image (image optional). Save an Excel worksheet as CSV UTF-8. Confirm replacement of the question bank.')], 'Do not manually add a Start Quiz button: the generator adds it when the question bank is nonempty. Each question supports 2 to 8 distinct answers.'),
('Configure quiz settings','Quiz settings | optional controls',fields('Quiz settings',[('[ ] Randomize question order','Unchecked for this tutorial'),('Seconds per question (late answers count as incorrect)','No time limit (0)'),('[ ] Store best scores and show leaderboard','Unchecked for this tutorial')],[]),[
('Choose the question order','Keep randomization off to see the questions in the same order as the tutorial. Turn it on if you want each attempt to shuffle questions.'),('Set a time limit','Set 0 for no limit, or enter seconds up to 3600. Late answers count as incorrect; the bot does not show a live countdown or advance by itself.'),('Decide about the leaderboard','Enable only if participants know Telegram user IDs will be visible. Best raw scores are stored in the selected database. For a new question bank, use a new database if you do not want mixed scores.'),('Save and preview','Click Save, open Preview and Refresh main menu. Start Quiz appears automatically.')], 'Active quiz progress is in memory and is lost if the bot restarts. The leaderboard is optional.'),
('Play the quiz and see feedback','Preview | question 1 and question 2',chat('GeneralQuizBot',[('bot','Question 1/2\nWhich planet is known as the Red Planet?'),('buttons','Earth | Mars | Venus | Jupiter'),('bot','Correct! Correct answer: Mars'),('button','Next / Results'),('bot','Question 2/2\nHow many sides does a triangle have?'),('buttons','2 | 3 | 4 | 5')],[]),[
('Start the quiz','In Preview, press Start Quiz. Select Mars for question 1. The feedback says Correct! Correct answer: Mars.'),('Continue to question 2','Press Next / Results in the desktop preview (Next question in Telegram). Select 3 for question 2.'),('Try a wrong answer too','Restart and select an incorrect option. The correct answer is displayed in the feedback. The same question cannot be scored twice.')], 'Illustrated quiz progression combines several sequential screens to show the flow. Actual preview displays one step at a time.'),
('View score and finish','Preview | automatically calculated results',chat('GeneralQuizBot',[('bot','Correct! Correct answer: 3'),('button','Next / Results'),('bot','Quiz completed!\nScore: 2/2 (100%)'),('button','Play again'),('button','Finish / Main menu')],[]),[
('Open the result','After the final feedback press Next / Results. Telegram uses View results after the last answer.'),('Verify the score','Two correct answers give 2/2 (100%); one correct gives 1/2 (50%); zero correct gives 0/2 (0%). No result menus need to be configured.'),('Finish or restart','Finish / Main menu returns to the welcome screen. Play again begins a new attempt.'),('Export your bot','Use the Preview, test & export tutorial to generate the Python project and run it independently.')], 'The desktop preview does not test Telegram networking or database persistence. Test the exported bot to confirm these features.'),
],
'workflows-replies.pdf':[
('Collect information with a workflow','Workflows | a simple service request',table('Workflows',['Workflow ID','Action','Value','Branch target'],[['request','Ask','Describe your request:',''],['request','Save','request_text',''],['request','Send','Received: {input}',''],['request','Menu','main','']]),[
('Create an ordered workflow','In Custom, open Workflows. Add the four rows above using the same Workflow ID. Ask waits for text, Save stores the latest text in the configured database, Send confirms it and Menu returns to main.'),('Connect a button','In Menus & buttons add main, row 0, label Report request, action Workflow, media Text, value request. The value must match the workflow ID.'),('Understand conditional branches','If equals compares the last input case-insensitively with Value. Branch target is a zero-based step number within the same workflow and must point to a later step. If it does not match, the next step runs.'),('Test after export','Preview displays the configured workflow reference, not actual input collection. Run the bot and press Report request, enter a sample message, and verify the response and database record.')], 'Reordering steps may require changing branch targets. The current editor is table-based; it is not a graphical workflow canvas.'),
('Set up automatic replies','Auto replies | exact keyword matching',table('Auto replies',['Keyword','Response'],[['hello','Hello! How can we help?'],['hours','Our office is open from 9 AM to 5 PM.'],['help','Select an option from the main menu.']]),[
('Add reply rules','Open Auto replies and click Add row for each keyword and response. Use the example above or your own text.'),('Check matching behaviour','The runtime matches the entire message case-insensitively. HELLO matches hello; hello there does not.'),('Combine with menus','You can use replies with any template. If a user is in an active Ask workflow, that workflow receives their text first.'),('Test on Telegram','Save, export and run the bot. Send the exact keyword to confirm the correct response.')], 'These are keyword rules, not AI-generated replies. Access restrictions still apply to user interaction.'),
],
'file-management.pdf':[
('Build a file ID storage bot','File template | record media references',fields('File management',[('[x] File ID storage (photos, documents, videos)','Enabled'),('Storage behavior','Store Telegram file IDs, not binary files.')],[]),[
('Create the File template','Click New > File. The template enables the file module and sets a welcome message explaining how to send media.'),('Check the setting','Open File management and confirm File ID storage is checked. In Project choose SQLite or MongoDB. Consider an authorized user allowlist for private storage.'),('Send a test file','Export and run the bot. In its Telegram chat send a photo, video or document. The bot replies Saved file ID: followed by the identifier.'),('Reuse the identifier','A file ID from the same bot can be used as the value of a Send message media button. The current module records references; it does not download binary files or provide a search/browse UI.')], 'Treat file identifiers and stored user information as private. Use a test bot and non-sensitive test media.'),
('Choose a database','Project and exported environment | SQLite or MongoDB',fields('Project',[('Database','SQLite'),('Alternative','MongoDB'),('Exported SQLite storage','data/bot.db'),('Exported MongoDB settings','MONGO_URI in .env')],[]),[
('Use SQLite for beginners','The exported bot creates its data directory. Workflows, file IDs and optional quiz scores are stored in data/bot.db as records.'),('Use MongoDB only if needed','Select MongoDB in Project. After export provide MONGO_URI in .env, pointing to an accessible MongoDB server. The generated bot uses the teleforge database and records collection.'),('Protect your data','Keep the database and .env private. Back up SQLite while the bot is stopped or use your MongoDB backup procedure.'),('Validate with a live bot','Save a workflow input or file ID, then inspect the database using an appropriate database viewer. The Windows builder does not include a database browser.')], 'SQLite uses a persistent volume in generated Docker Compose. MongoDB is external, not included in the generated container.'),
],
'forwarding.pdf':[
('Set up channel forwarding','Forwarding template | authorized channels only',fields('Source & destination',[('[x] Forward channel posts (authorized channels only)','Enabled'),('Source channel ID','-1001111111111'),('Destination channel ID','-1002222222222')],[]),[
('Create the Forwarding template','Click New > Forwarding, then open Source & destination. The template does not enable forwarding until you check the box.'),('Configure actual channel IDs','Replace the illustrative IDs with the real, distinct negative numeric IDs of channels you administer or have permission to use.'),('Grant Telegram permissions','Add the bot to the source channel so it receives channel posts and to the destination with permission to publish. Do not configure protected or unauthorized content for redistribution.'),('Test with a new post','Save, export and run the bot. Publish a harmless test message to the source and verify it arrives at the destination. Check the console for permission errors.')], 'Only new channel posts received while the bot is running are forwarded. Protected content is skipped. No historical backfill, content filter, copying restriction bypass or user-account session is included.'),
],
'moderation.pdf':[
('Build a keyword moderation bot','Moderation template | group permissions',fields('Moderation rules',[('[x] Group keyword moderation (delete matching non-admin messages)','Enabled'),('Group ID','-1003333333333'),('Blocked keywords (comma separated)','spamword, unwantedlink')],[]),[
('Create a Moderation project','Click New > Moderation. Open Moderation rules and check the enable box.'),('Set the group and words','Enter your actual negative numeric group ID and comma-separated keywords. The sample values above are placeholders.'),('Grant permissions','Add the bot to your test group and grant administrator rights to delete messages. Ensure it can receive the group messages you expect it to moderate.'),('Test carefully','Run the exported bot and send a matching test message as a non-admin member. Verify it is removed; send a harmless unmatched message and confirm it remains.')], 'Matching is case-insensitive substring matching in text messages. Administrators and the group creator are exempt. No warning, mute, ban or advanced spam detection is included.'),
],
 'test-export.pdf':[
('Preview and validate your design','Preview and Telegram test | different kinds of checks',chat('Preview',[('bot','Welcome! Choose an option.'),('button','About'),('button','Help')],['Refresh main menu']),[
('Preview the main menu','Click Preview and Refresh main menu. Navigate submenus and try the quiz if present. This uses the current project configuration.'),('Fix validation errors','Missing menu IDs, invalid rows, blank fields or invalid question answers can stop preview, save or export. Read the warning and correct the relevant table.'),('Understand the preview','It does not run a real bot. URL, message and workflow actions show configuration information, not a complete Telegram interaction.')], 'Run the exported bot to verify real Telegram layout, media, workflows, storage and permissions.'),
('Connect a Telegram bot','Telegram test | verify identity and send a test message',fields('Telegram test',[('Bot token','********************************'),('Test chat ID (start the bot first)','123456789'),('Status','Connected: @YourExampleBot')],['Check bot identity','Send test message']),[
('Get your token','In Telegram, open @BotFather and send /newbot. Choose a display name and a unique username ending in bot. Copy the private token.'),('Check bot identity','Paste the token in Telegram test and click Check bot identity. The token is masked and kept only in memory.'),('Send a test message','First open your bot chat in Telegram and press Start. Enter the numeric chat ID of a chat that has allowed the bot, then click Send test message.'),('Interpret the results','A successful identity check confirms Telegram recognizes the token, not that the generated bot is running. A message test also requires permission to send to that chat.')], 'Never put a real token in screenshots, GitHub, tutorials or code. If exposed, revoke it with BotFather.'),
('Generate and export Python code','Code editor and Export & settings | standalone source',code('Code editor',['# Generated bot.py (excerpt)','import asyncio, json, os, logging, re, sqlite3, time','from pathlib import Path','from aiogram import Bot, Dispatcher, F, Router','...','C = json.loads((ROOT / "config.json").read_text(...))','...'],['Generate / reset code','Check Python syntax']),[
('Generate the code','In Code editor select Generate / reset code. Confirm replacement if you have existing content. Check Python syntax validates syntax only, not runtime behaviour.'),('Handle custom edits','Editor content overrides bot.py when exporting. Regenerate to discard manual edits or to use the latest built-in runtime. Do not paste credentials.'),('Export the files','Open Export & settings. Export Python ZIP creates an archive; Export source folder creates a project subfolder in the chosen parent (the destination must not already exist).'),('Keep the complete project','You receive bot.py, config.json, requirements.txt, .env.example, Dockerfile, compose.yaml, README.md and ignore files; quiz_engine.py is included when required.')], 'The current generator exports a universal runtime and JSON configuration, not fully modular source generation. TeleForge is not needed to run the exported bot.'),
],
'deployment.pdf':[
('Run a generated bot on Windows','Deployment | Python and private environment file',code('Command Prompt - exported bot folder',['py -3.12 -m venv .venv','.venv\\Scripts\\activate','python -m pip install -r requirements.txt','copy .env.example .env','notepad .env','python bot.py']),[
('Extract the exported ZIP','Open the folder containing bot.py. In File Explorer address bar type cmd and press Enter. Install Python 3.12 on the machine that will run the bot if needed.'),('Create the environment','Run the first three commands shown. Copy .env.example to .env and open it in Notepad.'),('Configure credentials','Set BOT_TOKEN to your BotFather token. If you chose MongoDB, also set MONGO_URI. Save, close Notepad and run python bot.py.'),('Test the bot','Open the bot in Telegram and send /start. Leave the process running while testing. Press Ctrl+C to stop it; avoid running two polling instances with the same token.')], 'Do not commit .env or the data directory. Installing the TeleForge Windows application itself does not require separate Python; running exported bots does.'),
('Deploy with Docker or on a VPS','Deployment | run independently from the builder',code('Terminal - exported bot folder',['# Create .env from .env.example first.','# Set BOT_TOKEN and MONGO_URI if applicable.','docker compose up -d --build','docker compose logs -f','docker compose down']),[
('Prepare the host','Install Docker and Docker Compose on your server or supported desktop. Copy the generated project to a private folder on the host.'),('Configure .env','Create the environment file using the supplied example and enter your token and optional MongoDB URI. Never upload these credentials to GitHub.'),('Start and monitor','Run docker compose up -d --build. View logs with docker compose logs -f. Ctrl+C exits log viewing; docker compose down stops the bot.'),('Preserve records','The generated Compose file mounts a named volume for SQLite data. Back up that volume; do not delete it accidentally. MongoDB requires a separate reachable server.')], 'No hosting service is bundled with TeleForge. Your bot stays online only while its process and host are running.'),
('Build, update and troubleshoot','Export & settings | application maintenance',fields('Export & settings',[('Export Python ZIP','Export standalone bot archive'),('Export source folder','Export to a selected parent folder'),('Check GitHub releases','Manual network check'),('Open GitHub releases page','Browser'),('Switch light / dark theme','Toggle appearance')],[]),[
('Build from source if needed','Double-click build-windows.bat. The builder checks Python 3.12 x64 and Inno Setup before installing anything. Missing prerequisites require consent, Winget and possibly UAC approval.'),('Locate the installer','A full build outputs release/TeleForge-Setup.exe. The log is in build-logs. Use a full build for changed application files or help PDFs.'),('Check for updates','Use Check GitHub releases after the repository has a published release. This is a manual check, not an automatic updater. Open GitHub releases page to view it.'),('Troubleshoot or uninstall','If compilation fails, inspect build-logs. If a PDF cannot open, set a default PDF reader or use the displayed file path. Use Start > TeleForge > Uninstall TeleForge to remove the application; saved projects are not explicitly deleted.')], 'When dependencies are already detected, no prerequisite installation or UAC request is needed. Native build execution and live services require local testing.'),
],
}

def rgb(h): return HexColor(h)
def box(c,x,y,w,h,fill,stroke=None,r=5):
    c.setFillColor(rgb(fill)); c.setStrokeColor(rgb(stroke or fill)); c.roundRect(x,y,w,h,r,fill=1,stroke=bool(stroke))
def text(c,x,y,s,size=10,color=INK,bold=False):
    c.setFillColor(rgb(color)); c.setFont('Helvetica-Bold' if bold else 'Helvetica',size); c.drawString(x,y,str(s))
def wrap(c,x,y,s,width,size=10,color=INK,bold=False,leading=None):
    lead=leading or size*1.32; font='Helvetica-Bold' if bold else 'Helvetica'
    for part in str(s).split('\n'):
        for line in simpleSplit(part,font,size,width) or ['']:
            text(c,x,y,line,size,color,bold); y-=lead
    return y

def screen(c,x,y,w,h,s):
    typ,tab,data,buttons=s
    box(c,x,y,w,h,NAVY,r=8)
    text(c,x+13,y+h-18,'TeleForge 1.0  |  M4Mallu' if typ!='code' or tab=='Code editor' else tab,10,WHITE,True)
    if typ!='code' or tab=='Code editor':
        box(c,x+w-100,y+h-24,39,17,BLUE); text(c,x+w-91,y+h-18,'Help',8,WHITE)
        box(c,x+w-55,y+h-24,43,17,BLUE); text(c,x+w-48,y+h-18,'About',8,WHITE)
    top=y+h-36
    box(c,x+10,top-22,w-20,22,PANEL); text(c,x+19,top-14,tab,10,CYAN,True)
    top-=32
    bot=y+12+(25 if buttons else 0)
    if typ=='fields':
        rh=min(48,(top-bot)/max(len(data),1))
        for label,value in data:
            text(c,x+17,top-9,label,8.2,MUTED)
            box(c,x+16,top-rh+5,w-32,rh-18,PANEL,'#3b4b63',3)
            wrap(c,x+23,top-23,value or '(blank)',w-46,9,WHITE,leading=10)
            top-=rh
    elif typ=='choices':
        for i,(label,value) in enumerate(data):
            cw=(w-38)/2; xx=x+14+(i%2)*(cw+10); yy=top-48-(i//2)*54
            box(c,xx,yy,cw,47,BLUE if i==0 else PANEL,'#3b4b63')
            text(c,xx+8,yy+30,label,10,WHITE,True); wrap(c,xx+8,yy+16,value,cw-16,8,MUTED,leading=9)
    elif typ=='table':
        headers,rows=data; n=len(headers); tw=w-30
        if n==6: weights=[.12,.07,.15,.19,.13,.34]
        elif n==4 and 'Options' in headers[1]: weights=[.37,.32,.15,.16]
        elif n==4: weights=[.18,.18,.46,.18]
        elif n==2: weights=[.30,.70]
        else: weights=[1/n]*n
        widths=[tw*q for q in weights]; hh=31; rh=min(49,(top-bot-hh)/max(len(rows),1)); xx=x+15
        for label,cw in zip(headers,widths):
            box(c,xx,top-hh,cw-1,hh,PANEL,r=1); wrap(c,xx+4,top-10,label,cw-8,7.6,CYAN,True,9); xx+=cw
        top-=hh
        for i,row in enumerate(rows):
            xx=x+15
            for v,cw in zip(row,widths):
                box(c,xx,top-rh,cw-1,rh-1,'#23364c' if i%2==0 else PANEL,r=1)
                wrap(c,xx+4,top-12,v,cw-8,8.2,WHITE,leading=10); xx+=cw
            top-=rh
    elif typ=='chat':
        # compact chronological snapshots / preview blocks
        for kind,value in data:
            lines=sum(max(1,len(simpleSplit(p,'Helvetica',9,w-72))) for p in value.split('\n'))
            hh=max(22,lines*11+12)
            if kind=='buttons': hh=23
            xx=x+18; ww=w-36
            if kind in ('button','buttons'): fill=BLUE
            else: fill=PANEL
            box(c,xx,top-hh,ww,hh,fill,r=4)
            wrap(c,xx+9,top-12,value,ww-18,9,WHITE,kind=='button',11); top-=hh+5
    else:
        box(c,x+15,bot,w-30,top-bot,PANEL,r=3)
        for line in data:
            c.setFillColor(rgb(WHITE)); c.setFont('Courier',8.8); c.drawString(x+23,top-14,line[:92]); top-=16
    if buttons:
        xx=x+15; yy=y+11; widths=[max(42,len(b)*4.5+14) for b in buttons]; total=sum(widths)+5*(len(buttons)-1)
        scale=min(1,(w-30)/total)
        for b,bw in zip(buttons,widths):
            bw*=scale; box(c,xx,yy,bw,19,BLUE,r=3); text(c,xx+5,yy+6,b,7.3*scale,WHITE); xx+=bw+5*scale

def page(c,title,sub,sc,steps,note,topic,i,total):
    c.setFillColor(rgb(NAVY)); c.rect(0,H-74,W,74,fill=1,stroke=0)
    c.drawImage(str(ROOT/'teleforge/assets/teleforge.png'),34,H-58,36,36,mask='auto')
    text(c,82,H-34,'TELEFORGE  /  HELP LIBRARY',12,WHITE,True); text(c,82,H-51,'VERSION 1.0   |   M4Mallu / Alien Projects',9,MUTED)
    text(c,36,H-103,title,21,INK,True); text(c,36,H-122,sub,10,TEAL,True)
    # illustration region: 248 points tall; fields and chat use fixed internal sizing.
    sy=H-394; screen(c,36,sy,W-72,250,sc)
    text(c,36,sy-13,'Source-based screen illustration (not a Windows screenshot). Sample values are illustrative.',8,'#53677c')
    y=sy-35
    for j,(label,body) in enumerate(steps,1):
        box(c,36,y-3,19,19,TEAL,r=5); text(c,42,y+2,j,10,WHITE,True)
        text(c,63,y+3,label,11,INK,True)
        y=wrap(c,63,y-11,body,W-99,9.5,INK,leading=12)-13
    note_lines=sum(len(simpleSplit(p,'Helvetica',9,W-98)) for p in note.split('\n'))
    nh=note_lines*11+26
    # reserve footer; fail loudly if layout overflows
    if y-nh<42: raise RuntimeError(f'Page overflow: {title}: {y-nh}')
    box(c,36,y-nh,W-72,nh,LIGHT,r=5); text(c,47,y-13,'GOOD TO KNOW',8,TEAL,True); wrap(c,47,y-25,note,W-94,9,INK,leading=11)
    c.setStrokeColor(rgb('#cbd6e2')); c.line(36,34,W-36,34)
    text(c,36,20,topic.replace('.pdf','').replace('-',' ').title(),8,'#53677c')
    c.setFont('Helvetica',8); c.setFillColor(rgb('#53677c')); c.drawRightString(W-36,20,f'{i} / {total}')
    c.showPage()

for filename,pages in DOCS.items():
    c=canvas.Canvas(str(OUT/filename),pagesize=A4,pageCompression=1)
    c.setTitle('TeleForge 1.0 - '+filename.replace('.pdf','').replace('-',' ').title()); c.setAuthor('Renjith Rajan / M4Mallu')
    for i,p in enumerate(pages,1): page(c,*p,filename,i,len(pages))
    c.save()
print(f'Generated {len(DOCS)} PDFs, {sum(map(len,DOCS.values()))} pages.')
