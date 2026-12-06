"""Synthetic SSH finding browser acceptance; no host records or journal access."""
import argparse,json,os,shutil,sys,tempfile,time,re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.getuid()!=0
 sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/unit')]
 import dev
 from api.ssh_view import SshView
 from api.process_view import ProcessView
 from api.ssh_findings_view import FindingView
 from engine.detection.ssh_findings_store import Store
 from test_ssh_watchpoint import valid,plan,RULE,NOW
 from test_process_view import rows as process_rows
 from api import snapshot_search
 raw,selected=process_rows(25);process=ProcessView(raw,selected)
 from test_ssh_integration import event,row,selection
 dev.verify(ROOT,a.expected_manifest);e=valid()
 records=[]
 for i in range(33):
  value=json.loads(json.dumps(e));value['cursor']='synthetic-'+str(i)
  from engine.ingestion.m2_contract import event_id
  value['event_id']=event_id(value['source_id'],value['cursor']);records.append(row(value,i+1))
 view=SshView(records,selection(e));derived=Path(tempfile.mkdtemp(prefix='ssh-derived.',dir=dev.private_dir(a.output.absolute())));store=Store(derived/'store.sqlite',clock=lambda:NOW);events=[json.loads(x['envelope']) for x in records];selected_plan=plan(e);store.freeze(selected_plan,events)
 for value in events:store.put(selected_plan,value,RULE)
 store.complete(selected_plan);store.db.row_factory=__import__('sqlite3').Row;findings=FindingView([dict(x) for x in store.db.execute('SELECT * FROM findings')],view,evaluation_counts={'matched':33});store.close();mode=dict(scope='dashboard:read',unavailable=False,deny=False,hold=None,page_fault='none');pending=[];requests=[];page_requests=[];checks={};report={};context=None;stage='setup'
 work=Path(tempfile.mkdtemp(prefix='ssh-findings-browser.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
 try:
  with sync_playwright() as pw:
   context=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
   def deliver(r,value,kind):
    if mode['hold']==kind:pending.append((r,value));return
    return r.fulfill(json=value)
   def route(r):
    u=urlsplit(r.request.url);path=u.path
    if u.netloc!='hids-ssh.invalid':return r.abort()
    requests.append(path)
    if path=='/':return r.fulfill(path=str(a.assets/'dashboard.html'),content_type='text/html')
    if path.startswith('/assets/'):
     file=a.assets/path.lstrip('/');assert file.resolve().is_relative_to(a.assets);return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
    if path=='/v0/auth/redeem':return r.fulfill(json=dict(token='B'*43,scope=mode['scope'],idle_seconds=300,absolute_seconds=1800))
    if path=='/v0/auth/logout':return r.fulfill(json=dict(logged_out=True))
    if path=='/v0/dashboard':return r.fulfill(json=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',process=dict(available=True,snapshot=process.summary()),history=dict(available=False)))
    if path=='/v0/process/events':return deliver(r,process.page('process','B'*43,u.query[7:] if u.query else None),'process_page' if u.query else 'first_page')
    if path.startswith('/v0/process/events/'):return deliver(r,process.detail('process',path.rsplit('/',1)[-1]),'process_detail')
    if path=='/v0/search/process':return r.fulfill(json=snapshot_search.page(process,'process','B'*43,u.query.encode()))
    if path.startswith('/v0/ssh'):
     if mode['deny']:return r.fulfill(status=403,json=dict(error='denied'))
     if mode['unavailable']:return r.fulfill(status=404,json=dict(error='unavailable'))
     if path=='/v0/ssh/findings':
      page_requests.append(path+'?'+u.query)
      if mode['page_fault']=='unavailable':return r.fulfill(status=404,json=dict(error='unavailable'))
      value=findings.page('ssh-findings','B'*43,u.query[7:] if u.query else None)
      if mode['page_fault']=='invalid':value['format']='invalid'
      if mode['page_fault']=='counts':value.pop('evaluation_counts')
      if mode['page_fault']=='empty_counts':value['evaluation_counts']={}
      if mode['page_fault']=='changed':value['view_id']='f'*32
      return deliver(r,value,'finding_page' if u.query else 'first_page')
     if path.startswith('/v0/ssh/findings/'):return deliver(r,findings.detail('ssh-findings',path.rsplit('/',1)[-1]),'finding_detail')
     if path=='/v0/ssh/events':return r.fulfill(json=view.page('ssh','B'*43,u.query[7:] if u.query else None))
     if path.startswith('/v0/ssh/events/'):return deliver(r,view.detail('ssh',path.rsplit('/',1)[-1]),'ssh_detail')
    return r.fulfill(status=404,json=dict(error='unavailable'))
   context.route('**/*',route)
   context.add_init_script('(()=>{const real=window.fetch.bind(window);window.hidsPageDelay=false;window.hidsPageWaiting=false;window.fetch=async(...args)=>{const response=await real(...args);if(window.hidsPageDelay&&String(args[0]).split(\'?\')[0]==="/v0/ssh/findings"){window.hidsPageDelay=false;const text=await response.text();window.hidsPageWaiting=true;await new Promise(resolve=>window.hidsPageRelease=resolve);return new Response(text,{status:response.status,headers:response.headers});}return response;};})();')
   page=context.new_page();page.set_default_timeout(8000)
   def release_held():
    deadline=time.monotonic()+3
    while not pending:
     assert time.monotonic()<deadline,'expected a held response';page.wait_for_timeout(10)
    r,value=pending.pop(0);mode['hold']=None;r.fulfill(json=value)
   def open_session():page.goto('https://hids-ssh.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized')
   mode['scope']='dashboard:ssh';open_session();checks['old_ssh_scope_no_findings']=page.locator('#ssh-findings').count()==0 and page.get_by_role('navigation',name='Dashboard sections').get_by_role('link',name='SSH findings',exact=True).count()==0 and not any(p.startswith('/v0/ssh/findings') for p in requests)
   mode['scope']='dashboard:ssh-findings';open_session();section=page.get_by_role('region',name='SSH informational findings');buttons=section.get_by_test_id('ssh-finding');expect(buttons).to_have_count(20);checks['bounded_first_page']=True
   expect(section).to_contain_text('33 matched');expect(section).to_contain_text('Nothing evaluates automatically');expect(section).to_contain_text('Only the newest 32');checks['manual_meaning_and_count_limits']=True
   stage='page_recovery'
   recovery_nav=section.get_by_role('navigation',name='SSH findings pages',exact=True)
   for fault in ('unavailable','invalid','counts','empty_counts'):
       mode['page_fault']=fault;open_session();expect(section.get_by_role('button',name='Retry this page',exact=True)).to_be_visible();expect(section.get_by_role('alert')).to_contain_text('unavailable');expect(buttons).to_have_count(0);expect(page.get_by_test_id('status')).to_have_text('Authorized')
       request_path=page_requests[-1];auths=requests.count('/v0/auth/redeem');mode['page_fault']='none';retry=recovery_nav.get_by_role('button',name='Retry this page',exact=True);retry.focus();page.keyboard.press('Enter');expect(buttons).to_have_count(20)
       expect(page.locator('#ssh-findings')).to_be_focused();assert page_requests[-1]==request_path and requests.count('/v0/auth/redeem')==auths
       mode['page_fault']=fault;recovery_nav.get_by_role('button',name='Next SSH findings',exact=True).click();expect(section.get_by_role('alert')).to_contain_text('Still showing page 1');expect(buttons).to_have_count(20)
       request_path=page_requests[-1];mode['page_fault']='none'
       if fault=='unavailable':
           page.set_viewport_size(dict(width=320,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'findings-retry-error.png'));page.evaluate("document.documentElement.style.fontSize='100%'");page.set_viewport_size(dict(width=1100,height=800));page.evaluate('window.hidsPageDelay=true;window.hidsPageWaiting=false')
       recovery_nav.get_by_role('button',name='Retry this page',exact=True).click()
       if fault=='unavailable':
           page.wait_for_function('window.hidsPageWaiting===true');logout=page.get_by_role('button',name='Log out',exact=True);logout.focus();page.evaluate('window.hidsPageRelease()');expect(logout).to_be_focused()
       expect(buttons).to_have_count(12);assert page_requests[-1]==request_path and requests.count('/v0/auth/redeem')==auths;expect(section.get_by_role('alert')).to_have_count(0)
       recovery_nav.get_by_role('button',name='Previous SSH findings',exact=True).click();expect(buttons).to_have_count(20)
   checks['same_session_first_and_continuation_retry']=True;checks['failed_continuation_keeps_identified_previous_page']=True;checks['retry_preserves_newer_focus_and_enlarged_reflow']=True
   stage='changed_view_recovery';mode['page_fault']='changed';recovery_nav.get_by_role('button',name='Next SSH findings',exact=True).click();expect(section.get_by_role('alert')).to_contain_text('Still showing page 1');expect(buttons).to_have_count(20);mode['page_fault']='none';recovery_nav.get_by_role('button',name='Retry this page',exact=True).click();expect(buttons).to_have_count(12);recovery_nav.get_by_role('button',name='Previous SSH findings',exact=True).click();expect(buttons).to_have_count(20);checks['changed_finding_view_and_bad_counts_rejected_without_false_zero']=True
   stage='late_page_logout';page.evaluate('window.hidsPageDelay=true;window.hidsPageWaiting=false');recovery_nav.get_by_role('button',name='Next SSH findings',exact=True).click();page.wait_for_function('window.hidsPageWaiting===true');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');page.evaluate('window.hidsPageRelease()');page.wait_for_timeout(100);expect(section).to_have_count(0);checks['late_page_after_logout_cannot_restore_rows']=True;open_session();expect(buttons).to_have_count(20)
   stage='detail';buttons.first.focus();page.keyboard.press('Enter');panel=section.locator('.selected-detail');expect(panel).to_be_focused();expect(panel).to_contain_text('does not establish a password check or malicious intent');checks['keyboard_finding_detail']=True
   trigger=panel.get_by_role('button',name='Triggering SSH entry',exact=True);trigger.focus();page.keyboard.press('Enter');expect(panel.get_by_role('region',name='Triggering SSH entry')).to_be_visible();checks['source_open_preserves_trigger_keyboard_focus']=trigger.evaluate('(element)=>document.activeElement===element');expect(panel.locator('pre').first).to_contain_text('Invalid user');checks['exact_source_link']=True
   panel.get_by_role('button',name='Back to SSH finding row',exact=True).click();expect(buttons.first).to_be_focused();checks['return_focus']=True
   stage='source_busy_keyboard_focus';buttons.first.focus();page.keyboard.press('Enter');expect(panel).to_be_focused();trigger=panel.get_by_role('button',name='Triggering SSH entry',exact=True);mode['hold']='ssh_detail';trigger.focus();page.keyboard.press('Enter');expect(trigger).to_have_attribute('aria-disabled','true');expect(trigger).to_be_focused();count=len(requests);page.keyboard.press('Enter');page.wait_for_timeout(50);assert len(requests)==count and len(pending)==1;release_held();expect(trigger).to_have_attribute('aria-disabled','false');expect(trigger).to_be_focused();expect(panel.get_by_role('region',name='Triggering SSH entry')).to_be_visible();checks['busy_source_retains_focus_and_rejects_repeat_activation']=True
   panel.get_by_role('button',name='Back to SSH finding row',exact=True).click();expect(buttons.first).to_be_focused()
   stage='cancel_pending_source';buttons.first.click();expect(panel).to_be_focused();trigger=panel.get_by_role('button',name='Triggering SSH entry',exact=True);mode['hold']='ssh_detail';trigger.click();expect(trigger).to_have_attribute('aria-disabled','true');panel.get_by_role('button',name='Back to SSH finding row',exact=True).click();expect(buttons.first).to_be_enabled();expect(buttons.first).to_be_focused();release_held();expect(panel).to_have_count(0);expect(buttons.first).to_be_enabled();expect(section.get_by_role('button',name='Next SSH findings',exact=True)).to_be_enabled();checks['cancel_pending_source_clears_busy_and_ignores_late_result']=True
   stage='paging';section.get_by_role('button',name='Next SSH findings',exact=True).click();expect(buttons).to_have_count(12);expect(page.locator('#ssh-findings')).to_be_focused();expect(section.get_by_role('button',name='Next SSH findings',exact=True)).to_be_disabled();section.get_by_role('button',name='Previous SSH findings',exact=True).click();expect(buttons).to_have_count(20);checks['page_limit_and_focus']=True
   stage='late_page_keyboard_focus';mode['hold']='finding_page';section.get_by_role('button',name='Next SSH findings',exact=True).click();logout=page.get_by_role('button',name='Log out',exact=True);logout.focus();release_held();expect(buttons).to_have_count(12);expect(logout).to_be_focused();checks['late_page_preserves_newer_keyboard_focus']=True
   section.get_by_role('button',name='Previous SSH findings',exact=True).click();expect(buttons).to_have_count(20)
   stage='late_finding_keyboard_focus';mode['hold']='finding_detail';buttons.first.click();logout.focus();release_held();expect(panel).to_be_visible();expect(logout).to_be_focused();checks['late_finding_preserves_newer_keyboard_focus']=True
   panel.get_by_role('button',name='Back to SSH finding row',exact=True).click();expect(buttons.first).to_be_focused()
   stage='late_ssh_keyboard_focus';ssh=page.get_by_role('region',name='SSH journal messages');sshrows=ssh.locator('ul button');expect(sshrows).to_have_count(20);mode['hold']='ssh_detail';sshrows.first.click();logout.focus();release_held();sshpanel=ssh.locator('.selected-detail');expect(sshpanel).to_be_visible();expect(logout).to_be_focused();checks['late_ssh_preserves_newer_keyboard_focus']=True
   sshpanel.get_by_role('button',name='Back to SSH row',exact=True).click();expect(sshrows.first).to_be_focused()
   stage='late_process_keyboard_focus';mode['hold']='process_detail';page.get_by_test_id('process-event').first.click();logout.focus();release_held();expect(page.get_by_test_id('detail')).to_be_visible();expect(logout).to_be_focused();checks['late_process_preserves_newer_keyboard_focus']=True
   page.get_by_role('button',name='Back to selected row',exact=True).click()
   stage='late_process_page_keyboard_focus';pager=page.get_by_role('navigation',name='process events pages',exact=True);mode['hold']='process_page';pager.get_by_role('button',name='Next process events',exact=True).click();logout.focus();release_held();expect(page.get_by_test_id('process-event')).to_have_count(5);expect(logout).to_be_focused();checks['late_main_page_preserves_newer_keyboard_focus']=True
   pager.get_by_role('button',name='Previous process events',exact=True).click();expect(page.get_by_test_id('process-event')).to_have_count(20)
   stage='finding_shortcut';page.get_by_role('navigation',name='Dashboard sections').get_by_role('link',name='SSH findings',exact=True).click();expect(page.locator('#ssh-findings')).to_be_focused();checks['authorized_finding_shortcut_focus']=True
   expect(buttons.first).to_contain_text('Finding 1:');expect(buttons.first).to_have_attribute('aria-describedby',re.compile(r'^ssh-finding-time-[0-9a-f]{64}$'));expect(section.get_by_role('navigation',name='SSH findings pages')).to_have_attribute('aria-busy','false');checks['finding_rows_have_position_and_time_context']=True
   page.get_by_test_id('process-event').first.click();expect(page.get_by_test_id('detail')).to_be_focused();page.get_by_role('button',name='Back to selected row',exact=True).click();expect(page.get_by_test_id('search-process')).to_have_count(1);expect(buttons).to_have_count(20);checks['existing_sections_preserved_after_parent_update']=True
   stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");buttons.first.click();expect(panel).to_be_focused();checks['narrow_enlarged_text']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'findings-narrow.png'),full_page=False)
   stage='text_spacing_reflow';page.set_viewport_size(dict(width=320,height=800));spacing=page.add_style_tag(content="* { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important; } p { margin-bottom: 2em !important; }")
   panel.get_by_role('button',name='Triggering SSH entry',exact=True).click();expect(panel.get_by_role('region',name='Triggering SSH entry')).to_be_visible();panel.locator('summary').click();expect(panel.locator('details')).to_have_attribute('open','');checks['320px_enlarged_spaced_expanded_records_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   report['spacing_dimensions']=page.evaluate("({root:document.documentElement.scrollWidth,viewport:innerWidth,body:document.body.scrollWidth,overflow:Array.from(document.querySelectorAll('*')).filter(e=>e.scrollWidth>e.clientWidth+1 || e.getBoundingClientRect().right>innerWidth+1).slice(0,20).map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.slice(0,50),scroll:e.scrollWidth,client:e.clientWidth,left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right}))})")
   report['spacing_overflow']=page.evaluate("Array.from(document.querySelectorAll('main *')).filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,12).map(e=>({tag:e.tagName,text:e.textContent.slice(0,80),left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right}))")
   page.screenshot(path=str(work/'findings-spacing.png'),full_page=False)
   controls=section.locator('button,summary');checks['finding_controls_minimum_target_size']=all(box and box['width']>=24 and box['height']>=24 for control in controls.all() if control.is_visible() for box in [control.bounding_box()])
   stage='forced_colors';spacing.evaluate('(element)=>element.remove()');page.evaluate("document.documentElement.style.fontSize='100%'");page.set_viewport_size(dict(width=1100,height=800));page.emulate_media(forced_colors='active');assert page.evaluate("matchMedia('(forced-colors: active)').matches")
   page.keyboard.press('Tab')
   back=panel.get_by_role('button',name='Back to SSH finding row',exact=True);back.focus();focus_style=back.evaluate("element=>{const s=getComputedStyle(element);return {style:s.outlineStyle,width:parseFloat(s.outlineWidth),color:s.outlineColor,background:s.backgroundColor}}")
   report['forced_colors_focus_style']=focus_style
   checks['forced_colors_visible_keyboard_focus']=focus_style['style'] not in ('none','hidden') and focus_style['width']>=2 and focus_style['color']!=focus_style['background']
   page.keyboard.press('Enter');expect(buttons.first).to_be_focused();page.keyboard.press('Enter');expect(panel).to_be_focused();checks['forced_colors_keyboard_detail_roundtrip']=True
   page.screenshot(path=str(work/'findings-forced-colors.png'),full_page=False);page.emulate_media(forced_colors='none')
   stage='logout';page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['logout_removes_findings']=page.locator('#ssh-findings').count()==0
   stage='unavailable';mode['unavailable']=True;open_session();expect(page.get_by_text('SSH findings unavailable.',exact=False)).to_be_visible();checks['unavailable_preserves_session']=page.get_by_test_id('status').inner_text()=='Authorized';mode['unavailable']=False
   stage='denial';open_session();expect(buttons).to_have_count(20);mode['deny']=True;buttons.first.click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['denial_clears_findings']=page.locator('#ssh-findings').count()==0
 except BaseException as exc:
  import traceback
  (work/'failure.txt').write_text(traceback.format_exc());report.update(error_type=type(exc).__name__,stage=stage)
 finally:
  if context:
   try:context.close()
   except Exception:pass
  shutil.rmtree(home);dev.verify(ROOT,a.expected_manifest);report.update(checks=checks,passed=bool(checks) and all(checks.values()) and 'error_type' not in report);(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(not report['passed'])
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
