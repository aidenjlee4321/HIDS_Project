"""Synthetic SSH browser acceptance; no host records or journal access."""
import argparse,json,os,shutil,sys,tempfile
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
 from test_process_view import rows as process_rows
 from api import snapshot_search
 raw,selected=process_rows(6);process=ProcessView(raw,selected)
 from test_ssh_integration import event,row,selection
 dev.verify(ROOT,a.expected_manifest);e=event();e['fields']['MESSAGE']='<img src=x onerror="window.hidsInjected=true">\u202e\x1b synthetic SSH message'
 records=[]
 for i in range(25):
  value=json.loads(json.dumps(e));value['cursor']='synthetic-'+str(i)
  from engine.ingestion.m2_contract import event_id
  value['event_id']=event_id(value['source_id'],value['cursor']);records.append(row(value,i+1))
 view=SshView(records,selection(e));mode=dict(scope='dashboard:read',unavailable=False,deny=False,page_fault='none');requests=[];page_requests=[];checks={};report={};context=None;stage='setup'
 work=Path(tempfile.mkdtemp(prefix='ssh-browser.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
 try:
  with sync_playwright() as pw:
   context=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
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
    if path=='/v0/process/events':return r.fulfill(json=process.page('process','B'*43,u.query[7:] if u.query else None))
    if path.startswith('/v0/process/events/'):return r.fulfill(json=process.detail('process',path.rsplit('/',1)[-1]))
    if path=='/v0/search/process':return r.fulfill(json=snapshot_search.page(process,'process','B'*43,u.query.encode()))
    if path.startswith('/v0/ssh'):
     if mode['deny']:return r.fulfill(status=403,json=dict(error='denied'))
     if mode['unavailable']:return r.fulfill(status=404,json=dict(error='unavailable'))
     if path=='/v0/ssh/events':
      page_requests.append(path+'?'+u.query)
      if mode['page_fault']=='unavailable':return r.fulfill(status=404,json=dict(error='unavailable'))
      value=view.page('ssh','B'*43,u.query[7:] if u.query else None)
      if mode['page_fault']=='invalid':value['format']='invalid'
      return r.fulfill(json=value)
     if path.startswith('/v0/ssh/events/'):return r.fulfill(json=view.detail('ssh',path.rsplit('/',1)[-1]))
    return r.fulfill(status=404,json=dict(error='unavailable'))
   context.route('**/*',route)
   context.add_init_script('(()=>{const real=window.fetch.bind(window);window.hidsPageDelay=false;window.hidsPageWaiting=false;window.fetch=async(...args)=>{const response=await real(...args);if(window.hidsPageDelay&&String(args[0]).split(\'?\')[0]==="/v0/ssh/events"){window.hidsPageDelay=false;const text=await response.text();window.hidsPageWaiting=true;await new Promise(resolve=>window.hidsPageRelease=resolve);return new Response(text,{status:response.status,headers:response.headers});}return response;};})();')
   page=context.new_page();page.set_default_timeout(8000)
   def open_session():page.goto('https://hids-ssh.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized')
   open_session();checks['old_scope_has_no_ssh_ui_or_fetch']=page.locator('#ssh-history').count()==0 and not any(p.startswith('/v0/ssh') for p in requests)
   mode['scope']='dashboard:ssh';open_session();section=page.get_by_role('region',name='SSH journal messages');buttons=section.locator('ul button');expect(buttons).to_have_count(20);checks['fresh_scope_loads_bounded_list']=True
   stage='page_recovery'
   recovery_nav=section.get_by_role('navigation',name='SSH history pages',exact=True)
   for fault in ('unavailable','invalid'):
       mode['page_fault']=fault;open_session();expect(section.get_by_role('button',name='Retry this page',exact=True)).to_be_visible();expect(section.get_by_role('alert')).to_contain_text('unavailable');expect(buttons).to_have_count(0);expect(page.get_by_test_id('status')).to_have_text('Authorized')
       request_path=page_requests[-1];auths=requests.count('/v0/auth/redeem');mode['page_fault']='none';retry=recovery_nav.get_by_role('button',name='Retry this page',exact=True);retry.focus();page.keyboard.press('Enter');expect(buttons).to_have_count(20)
       expect(page.locator('#ssh-history')).to_be_focused();assert page_requests[-1]==request_path and requests.count('/v0/auth/redeem')==auths
       mode['page_fault']=fault;recovery_nav.get_by_role('button',name='Next SSH messages',exact=True).click();expect(section.get_by_role('alert')).to_contain_text('Still showing page 1');expect(buttons).to_have_count(20)
       request_path=page_requests[-1];mode['page_fault']='none'
       if fault=='unavailable':
           page.set_viewport_size(dict(width=320,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'ssh-retry-error.png'));page.evaluate("document.documentElement.style.fontSize='100%'");page.set_viewport_size(dict(width=1100,height=800));page.evaluate('window.hidsPageDelay=true;window.hidsPageWaiting=false')
       recovery_nav.get_by_role('button',name='Retry this page',exact=True).click()
       if fault=='unavailable':
           page.wait_for_function('window.hidsPageWaiting===true');logout=page.get_by_role('button',name='Log out',exact=True);logout.focus();page.evaluate('window.hidsPageRelease()');expect(logout).to_be_focused()
       expect(buttons).to_have_count(5);assert page_requests[-1]==request_path and requests.count('/v0/auth/redeem')==auths;expect(section.get_by_role('alert')).to_have_count(0)
       recovery_nav.get_by_role('button',name='Previous SSH messages',exact=True).click();expect(buttons).to_have_count(20)
   checks['same_session_first_and_continuation_retry']=True;checks['failed_continuation_keeps_identified_previous_page']=True;checks['retry_preserves_newer_focus_and_enlarged_reflow']=True
   stage='late_page_logout';page.evaluate('window.hidsPageDelay=true;window.hidsPageWaiting=false');recovery_nav.get_by_role('button',name='Next SSH messages',exact=True).click();page.wait_for_function('window.hidsPageWaiting===true');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');page.evaluate('window.hidsPageRelease()');page.wait_for_timeout(100);expect(section).to_have_count(0);checks['late_page_after_logout_cannot_restore_rows']=True;open_session();expect(buttons).to_have_count(20)
   stage='sibling_reconciliation';page.get_by_test_id('process-event').first.click();expect(page.get_by_test_id('detail')).to_be_focused();page.get_by_role('button',name='Back to selected row',exact=True).click();expect(page.get_by_test_id('search-process')).to_have_count(1);page.get_by_test_id('search-process').get_by_role('button',name='Apply Process activity filters',exact=True).click();expect(page.get_by_test_id('search-process').get_by_test_id('search-count')).to_contain_text('6 matches in 6');checks['ssh_and_existing_search_remain_single_after_parent_updates']=True
   stage='hostile_text';expect(buttons.first).to_contain_text('\\u{202e}');expect(buttons.first).to_contain_text('\\u{1b}');checks['hostile_message_is_text']=page.locator('img').count()==0 and not page.evaluate('window.hidsInjected===true')
   stage='detail';buttons.first.click();panel=section.locator('.selected-detail');expect(panel).to_be_focused();expect(panel.get_by_text('Message · escaped text',exact=True)).to_be_visible();checks['detail_focus_and_time_roles']=panel.get_by_text('Journal realtime · microseconds',exact=True).count()==1
   panel.get_by_role('button',name='Back to SSH row',exact=True).click();expect(buttons.first).to_be_focused();checks['return_focus']=True
   stage='paging';section.get_by_role('button',name='Next SSH messages',exact=True).click();expect(buttons).to_have_count(5);expect(page.locator('#ssh-history')).to_be_focused();expect(section.get_by_role('button',name='Next SSH messages',exact=True)).to_be_disabled();section.get_by_role('button',name='Previous SSH messages',exact=True).click();expect(buttons).to_have_count(20);checks['paging_and_short_final_page']=True
   stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");buttons.first.click();expect(panel).to_be_focused();checks['narrow_two_hundred_percent_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'ssh-narrow.png'),full_page=False)
   stage='logout';page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['logout_removes_sensitive_rows']=page.locator('#ssh-history').count()==0
   stage='unavailable';mode['unavailable']=True;open_session();expect(page.get_by_text('SSH history is unavailable in this snapshot.',exact=False)).to_be_visible();checks['unavailable_preserves_authorization']=page.get_by_test_id('status').inner_text()=='Authorized';mode['unavailable']=False
   stage='server_denial';open_session();expect(buttons).to_have_count(20);mode['deny']=True;buttons.first.click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['server_denial_clears_ssh']=page.locator('#ssh-history').count()==0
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
