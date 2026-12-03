"""Synthetic browser uses actual frozen-view search, with no host data or endpoints."""
import argparse,hashlib,json,os,shutil,sys,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.getuid()!=0
 sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/unit')]
 import dev
 from api import snapshot_search as search
 from api.process_view import ProcessView
 from api.history_view import FrozenView
 from engine.ingestion import process_contract as c
 from test_process_view import rows
 from test_history_view import fixture
 dev.verify(ROOT,a.expected_manifest);raw,selected=rows(45);row=raw['events'][0];e=c.decode(row['envelope'].encode());e['native']['tgid']=909;e['normalized']['process']['pid']=909;row['pid']=909;row['envelope']=c.dump(e);row['digest']=hashlib.sha256(row['envelope'].encode()).hexdigest()
 process=ProcessView(raw,selected);history=FrozenView(fixture());summary=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',process=dict(available=True,snapshot=process.summary()),history=dict(available=True,snapshot=history.summary()))
 mode=dict(scope='dashboard:read',invalid=False,deny=False);requests=[];checks={};report={};context=None;stage='setup'
 work=Path(tempfile.mkdtemp(prefix='snapshot-search-browser.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
 try:
  with sync_playwright() as pw:
   context=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,timezone_id='America/Los_Angeles',viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
   def route(r):
    u=urlsplit(r.request.url)
    if u.netloc!='hids-search.invalid':return r.abort()
    path=u.path;requests.append(path)
    if path=='/':return r.fulfill(path=str(a.assets/'dashboard.html'),content_type='text/html')
    if path.startswith('/assets/'):
     file=a.assets/path.lstrip('/');assert file.resolve().is_relative_to(a.assets);return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
    if path=='/v0/auth/redeem':return r.fulfill(json=dict(token='B'*43,scope=mode['scope'],idle_seconds=300,absolute_seconds=1800))
    if path=='/v0/dashboard':return r.fulfill(json=summary)
    if path=='/v0/auth/logout':return r.fulfill(json=dict(logged_out=True))
    if path in search.PATHS.values():
     if mode['deny']:return r.fulfill(status=403,json=dict(error='denied'))
     if mode['invalid']:return r.fulfill(status=400,json=dict(error='invalid search'))
     family=next(k for k,v in search.PATHS.items() if v==path)
     try:return r.fulfill(json=search.page(process if family=='process' else history,family,'B'*43,u.query.encode()))
     except search.InvalidSearch:return r.fulfill(status=400,json=dict(error='invalid search'))
    for family,base,view,kind in [('process','/v0/process/events',process,'process'),('events','/v0/history/events',history,'events'),('findings','/v0/history/findings',history,'findings')]:
     if path==base:
      cursor=u.query[7:] if u.query else None;return r.fulfill(json=view.page(kind,'B'*43,cursor))
     if path.startswith(base+'/'):return r.fulfill(json=view.detail(kind,path[len(base)+1:]))
    return r.abort()
   context.route('**/*',route)
   context.add_init_script("""(()=>{const real=fetch.bind(window);window.hidsHold=false;window.hidsWaiting=false;window.fetch=async(...args)=>{const response=await real(...args);if(window.hidsHold&&String(args[0]).startsWith('/v0/search/process')){window.hidsHold=false;const text=await response.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(text,{status:response.status,headers:response.headers});}return response;};})();""")
   page=context.new_page();page.set_default_timeout(8000)
   def open_session():page.goto('https://hids-search.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('process-event')).to_have_count(20)
   open_session();checks['legacy_scope_no_search_ui_or_requests']=page.get_by_role('heading',name='Search this authorized snapshot',exact=True).count()==0 and not any(p.startswith('/v0/search/') for p in requests)
   mode['scope']='dashboard:search';open_session();group=page.get_by_test_id('search-process');pid=group.get_by_label('Process ID',exact=True);apply=group.get_by_role('button',name='Apply Process activity filters',exact=True);clear=group.get_by_role('button',name='Clear Process activity filters',exact=True)
   checks['search_is_explicit_not_prefetched']=not any(p.startswith('/v0/search/') for p in requests)
   stage='beyond_first_page';pid.fill('909');apply.click();expect(group.get_by_test_id('search-count')).to_contain_text('1 matches in 45');expect(group.get_by_role('heading',name='Search results · Process activity')).to_be_focused();checks['search_finds_row_beyond_visible_page']=True
   group.get_by_role('button',name='Thread created · Process 909').click();expect(page.get_by_test_id('detail')).to_be_focused();page.get_by_role('button',name='Back to selected row',exact=True).click();expect(group.get_by_role('button',name='Thread created · Process 909')).to_be_focused();checks['search_detail_return_focus']=True
   stage='whole_snapshot_paging';clear.click();expect(group.get_by_test_id('search-count')).to_contain_text('45 matches in 45');next_button=group.get_by_role('button',name='Next Process activity search results',exact=True);previous=group.get_by_role('button',name='Previous Process activity search results',exact=True);next_button.click();expect(group.get_by_test_id('search-count')).to_contain_text('Page 2');next_button.click();expect(group.get_by_test_id('search-count')).to_contain_text('Page 3');expect(next_button).to_be_disabled();previous.click();expect(group.get_by_test_id('search-count')).to_contain_text('Page 2');checks['deterministic_search_paging']=True
   stage='empty_invalid';pid.fill('999');apply.click();expect(group.get_by_text('No matching records',exact=False)).to_be_visible();mode['invalid']=True;pid.fill('909');apply.click();expect(group.get_by_text('These filters were rejected.',exact=False)).to_be_visible();expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(group.get_by_text('Applied filters:',exact=False)).to_contain_text('pid = 999');checks['invalid_query_preserves_applied_result_and_auth']=True;mode['invalid']=False
   stage='late_apply';page.evaluate('window.hidsHold=true;window.hidsWaiting=false');apply.click();page.wait_for_function('window.hidsWaiting');pid.fill('41');apply.click();expect(group.get_by_test_id('search-count')).to_contain_text('44 matches in 45');page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);expect(group.get_by_text('Applied filters:',exact=False)).to_contain_text('pid = 41');checks['late_apply_cannot_replace_newer_filters']=True
   stage='pending_keyboard_focus';page.evaluate('window.hidsHold=true;window.hidsWaiting=false');apply.click();page.wait_for_function('window.hidsWaiting');page.keyboard.press('Tab');expect(clear).to_be_focused();page.evaluate('window.hidsRelease()');expect(group.get_by_text('Searching the whole authorized snapshot',exact=False)).to_have_count(0);expect(clear).to_be_focused();checks['pending_search_does_not_steal_new_keyboard_focus']=True
   stage='families';audit=page.get_by_test_id('search-events');audit.get_by_role('button',name='Apply Audit execution events filters',exact=True).click();expect(audit.get_by_role('heading',name='Search results · Audit execution events')).to_be_visible();finding=page.get_by_test_id('search-findings');finding.get_by_role('button',name='Apply Findings filters',exact=True).click();expect(finding.get_by_test_id('search-count')).to_contain_text('1 matches');checks['independent_audit_and_triggered_finding_search']=True
   stage='literal_utc';pid.fill('');stamp=process._events[process._event_order[0]]['envelope']['timestamps']['observed_at'];literal=stamp[:19];group.get_by_label('From · UTC (inclusive)',exact=True).fill(literal);apply.click();expect(group.get_by_test_id('search-count')).to_contain_text('45 matches in 45');group.get_by_label('From · UTC (inclusive)',exact=True).fill('');group.get_by_label('Before · UTC (exclusive)',exact=True).fill(literal);apply.click();expect(group.get_by_text('No matching records',exact=False)).to_be_visible();checks['literal_utc_boundaries_in_non_utc_browser']=True;clear.click();expect(group.get_by_test_id('search-count')).to_contain_text('45 matches in 45')
   stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");checks['search_two_hundred_percent_narrow_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');group.locator('form').screenshot(path=str(work/'search-controls-narrow.png'))
   stage='logout_late';page.evaluate('window.hidsHold=true;window.hidsWaiting=false');apply.click();page.wait_for_function('window.hidsWaiting');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);checks['logout_erases_search_and_pending_responses']=page.get_by_test_id('search-process').count()==0
   stage='server_denial';open_session();mode['deny']=True;page.get_by_test_id('search-process').get_by_role('button',name='Apply Process activity filters',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['denial_clears_all_protected_search']=page.get_by_test_id('search-process').count()==0 and page.get_by_test_id('process-event').count()==0
 except BaseException as exc:report.update(error_type=type(exc).__name__,stage=stage,diagnostic=str(exc)[-1800:])
 finally:
  if context:
   try:context.close()
   except Exception:pass
  shutil.rmtree(home);dev.verify(ROOT,a.expected_manifest);report.update(checks=checks,passed=bool(checks) and all(checks.values()) and 'error_type' not in report);(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(not report['passed'])
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
