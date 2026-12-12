"""Run from repo root with Python Playwright and Chromium. Firebase is stubbed."""
from pathlib import Path
import re, os
from playwright.sync_api import sync_playwright

key = "requested enclosing confirm invoice manufacturer meet inspector certificate receive regret stock look_into delay refer concerning distribution solved arisen claim touch".replace('_',' ').split()
key[11:13] = ['look into']
mock = """
const firebaseConfig={}, initializeApp=()=>({}), getFirestore=()=>({}), getAuth=()=>({}),
 onAuthStateChanged=()=>{}, doc=(db,c,id)=>c+'/'+id, collection=()=>0,
 serverTimestamp=()=>1, getDocs=async()=>window.rows.map(x=>({id:x.seat,data:()=>x})),
 getDoc=async()=>({data:()=>({status:'published',submissionsOpen:window.accepting}),exists:()=>true,metadata:{fromCache:false}}),
 getDocFromServer=getDoc, onSnapshot=(ref,opt,cb)=>{getDoc().then(s=>cb({...s,exists:()=>ref.startsWith('quizzes/')}));return ()=>{}},
 writeBatch=()=>{const writes=[];return {set:(r,d)=>writes.push(d),commit:async()=>window.saved.push(writes)}};
 window.accepting=true;window.saved=[];window.confirm=t=>{window.msg=t;return window.agree};window.alert=t=>window.msg=t;
"""
def load(teacher=False):
    html=Path('trade-english-51-60-test'+('-teacher' if teacher else '')+'.html').read_text()
    assert 'import {' in html
    html=re.sub(r'^import .*$', '',html,flags=re.M).replace('<script type="module">','<script>'+mock)
    page.route('**/*',lambda r:r.fulfill(content_type='text/html',body=html))
    page.goto('http://localhost/test')
    page.unroute('**/*')

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page=browser.new_page(viewport={'width':360,'height':740})
    page.set_default_timeout(2500)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    load()
    page.fill('#seat','8')
    page.click('button[type=submit]')
    page.click('#start')
    for i,x in enumerate(page.locator('.blank').all()):
        x.fill(key[i])
    page.click('#reviewNow')
    page.click('#backEdit')
    assert '原題 52' in page.inner_text('#app')
    page.evaluate("""k=>{let i=0;for(const q of Q)for(let n=0;n<q.blanks;n++)answers[q.id+'_'+n]=k[i++];renderReview()}""",key[:16]+['   ']+key[17:])
    page.get_by_text('第 59 題第 2 格',exact=True).click()
    assert page.input_value('[data-key="59_2"]')=='arisen'
    page.click('#reviewNow')
    page.click('#confirmSubmit')
    assert page.evaluate("msg.includes('未填 1 格') && !saved.length")
    page.evaluate('window.agree=true;window.accepting=false')
    page.click('#confirmSubmit')
    assert page.evaluate("msg.includes('停止收件') && !saved.length")
    page.evaluate('window.accepting=true')
    page.click('#confirmSubmit')
    result,marker=page.evaluate('saved[0]')
    assert result['answers']==key[:16]+['']+key[17:] and marker=={'submitted':True}
    assert result['seat']=='08'
    load(True)
    page.evaluate('async rows=>{window.rows=rows;await renderTeacher()}',[result,{'class':'82A','seat':'09','answers':key},{'class':'82A','seat':'10','answers':['']*20}])
    assert page.locator('table').first.locator('tbody tr td:nth-child(3)').all_text_contents()==['95','100','0']
    stats=page.locator('table').last.locator('tbody tr')
    assert stats.count()==20 and stats.nth(16).locator('td').all_text_contents()==['59-2','2','2','66.7%']
    assert not errors,errors
    print('PASS review, edit, cancel, closed gate, submit, grades and statistics')
