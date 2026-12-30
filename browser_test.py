# Full user journey in a real browser. AI is a local stub. Needs Python Playwright.
import os,json,subprocess,time,threading
from http.server import BaseHTTPRequestHandler,HTTPServer
from playwright.sync_api import sync_playwright
class Stub(BaseHTTPRequestHandler):
  def do_POST(s):
    b=json.loads(s.rfile.read(int(s.headers['content-length'])));m=b['messages'][-1]['content']
    r={'stop_reason':'tool_use','content':[{'type':'tool_use','id':'1','name':'suggest_to_care_team','input':{'suggestion':'Review diet'}}]} if b.get('tools') and isinstance(m,str) else {'content':[{'type':'text','text':'Stub reply'}]}
    s.send_response(200);s.end_headers();s.wfile.write(json.dumps(r).encode())
  def log_message(*a):pass
threading.Thread(target=HTTPServer(('127.0.0.1',3996),Stub).serve_forever,daemon=True).start()
env={**os.environ,'DB':':memory:','PORT':'3997','ADMIN_EMAIL':'a@x.test','ADMIN_PASSWORD':'test-password-1','ANTHROPIC_API_KEY':'test','AI_URL':'http://127.0.0.1:3996'}
srv=subprocess.Popen(['node','server.js'],env=env,stderr=subprocess.DEVNULL);time.sleep(1);errors=[];PW='test-password-1'
def box(g,t):return g.locator(f'main section:has(> h2:text-is("{t}"))')
def press(g,scope,label):
  g.evaluate("document.querySelector('#msg').textContent=''");scope.locator(f'button:text-is("{label}")').first.click()
  g.wait_for_function("!['','Working…'].includes(document.querySelector('#msg').textContent)")
  m=g.inner_text('#msg');assert m in ('Saved','Uploaded','Reply received','Booked'),f'{label}: {m}'
def tab(g,n):g.click(f'header button:text-is("{n}")');g.wait_for_timeout(700)
def fill(scope,v):
  for k,x in v.items():
    el=scope.locator(f'[name={k}]').first
    if el.evaluate('e=>e.tagName')=='SELECT':el.select_option(label=x)
    elif el.get_attribute('type')=='checkbox':el.check()
    else:el.fill(x)
def add(g,title,v,label):s=box(g,title);fill(s,v);press(g,s,label)
def fill_row(g):
  r=g.locator('main tr:has-text("Synthetic Patient")').last;r.locator('select').select_option(label='Nurse');return r
try:
  with sync_playwright() as p:
    br=p.chromium.launch()
    def login(email,org='',w=1200):
      g=br.new_page(viewport={'width':w,'height':800},bypass_csp=True);g.on('pageerror',lambda e:errors.append(str(e)));g.goto('http://127.0.0.1:3997')
      g.fill('[name=org]',org);g.fill('[name=email]',email);g.fill('[name=password]',PW);g.click('form button');g.wait_for_selector('header >> text=Sign out');g.wait_for_timeout(500);return g
    op=login('a@x.test');tab(op,'Organizations');add(op,'New organization',{'slug':'clinic','name':'Clinic','email':'c@x.test','password':PW},'Create organization')
    a=login('c@x.test','clinic');tab(a,'Users');add(a,'Create account',{'name':'Doc','email':'d@x.test','password':PW,'role':'doctor'},'Create account')
    tab(a,'Subscription');add(a,'Your subscription',{'plan':'Starter'},'Change plan');assert 'trialing' in box(a,'Your subscription').inner_text()
    d=login('d@x.test','clinic');add(d,'Register patient',{'name':'Synthetic Patient','email':'p@x.test','password':PW},'Register patient')
    d.click('button:text-is("Open")');d.wait_for_timeout(700);press(d,box(d,'Care services'),'Assign service')
    tab(a,'Assistants');a.locator('[name=file]').set_input_files({'name':'guide.txt','mimeType':'text/plain','buffer':b'Fibre helps digestion'});press(a,box(a,'Knowledge documents'),'Upload document')
    add(a,'New assistant',{'name':'Helper','description':'d','prompt':'p','t_suggest_to_care_team':'1'},'Create draft')
    for s in ['testing','published']:
      a.click(f'button:text-is("Move to {s}")');a.wait_for_timeout(900)
    tab(d,'Patients');d.click('button:text-is("Open")');d.wait_for_timeout(700);press(d,box(d,'Care services'),'Assign assistant')
    tab(a,'Services');add(a,'Progress measures',{'name':'Weight','unit':'kg'},'Add measure')
    tab(a,'Users');add(a,'Create account',{'name':'Nurse','email':'n@x.test','password':PW,'role':'care team'},'Create account')
    tab(a,'Patients');press(a,fill_row(a),'Assign')
    n=login('n@x.test','clinic',375);n.click('button:text-is("Open")');n.wait_for_timeout(900);assert 'Synthetic Patient' in n.inner_text('main');assert n.locator('button:text-is("Assign service")').count()==0
    m=login('p@x.test','clinic',375)
    press(m,box(m,'AI consent and your data'),'I agree')
    add(m,'Helper',{'message':'What about fibre?'},'Send message');assert 'guide.txt' in box(m,'Helper').inner_text()
    add(m,'Progress',{'value':'70'},'Add reading')
    add(m,'Appointments',{'at':'2099-01-01T10:00','reason':'Review'},'Book appointment')
    if m.evaluate('document.documentElement.scrollWidth-innerWidth')>2:errors.append('patient page overflows on phone')
    tab(d,'Patients');d.click('button:text-is("Open")');d.wait_for_timeout(700);press(d,box(d,'AI suggestions to review'),'Approve')
    t=d.inner_text('main');assert all(x in t for x in ['Approved AI suggestion','What about fibre?','Weight','Review'])
    br.close()
finally:srv.terminate()
print('\n'.join(errors) or 'BROWSER JOURNEY PASS')
