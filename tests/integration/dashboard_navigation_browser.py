"""Synthetic intercepted dashboard navigation/reflow checks; no HIDS endpoints."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert os.getuid()!=0
 sys.path.insert(0,str(ROOT/'scripts'));import dev;dev.verify(ROOT,a.expected_manifest)
 work=Path(tempfile.mkdtemp(prefix='navigation-browser.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
 stamp='2026-11-14T12:00:00.000000Z'
 process=[dict(event_id='11000000-0000-4000-8000-%012d'%n,action='exec',pid=n+10,tid=n+10,observed_at=stamp) for n in range(25)]
 events=[dict(event_id='%064d'%n,exe_preview=dict(text='/synthetic/program',truncated=False),pid=n+20,evaluation_state='unevaluated',imported_at=stamp) for n in range(21)]
 findings=[dict(finding_id='%064x'%(n+1),event_id=events[0]['event_id'],explanation='Synthetic informational condition; not a verdict.') for n in range(2)]
 summary=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',process=dict(available=True,snapshot=dict(counts=dict(events=25),view_loaded_at=stamp)),history=dict(available=True,snapshot=dict(counts=dict(events=21,findings=2),view_loaded_at=stamp)))
 fixture=dict(scope='dashboard:read',fail_next=False,first_unavailable=False,bad_row=False,expire=False,page_fault='none',fault_family=None);requests=[];page_requests=[];checks={};report={};context=None;stage='setup'
 try:
  with sync_playwright() as p:
   context=p.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
   def route(r):
    url=urlsplit(r.request.url)
    if url.netloc!='hids-ui.invalid':return r.abort()
    path=url.path;requests.append(path)
    if path=='/':return r.fulfill(path=str(a.assets/'dashboard.html'),content_type='text/html')
    if path.startswith('/assets/'):
     file=a.assets/path.lstrip('/');assert file.resolve().is_relative_to(a.assets)
     return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
    if path=='/v0/auth/redeem':value=dict(token='B'*43,scope=fixture['scope'],absolute_seconds=1800,idle_seconds=300)
    elif fixture['expire'] and path.startswith('/v0/'):return r.fulfill(status=403,json={'error':'denied'})
    elif path=='/v0/dashboard':value=summary
    elif path in ('/v0/process/events','/v0/history/events','/v0/history/findings'):
     cursor=parse_qs(url.query).get('cursor',[None])[0]
     page_requests.append(path+'?'+url.query)
     if fixture['fault_family']==path and fixture['page_fault']=='unavailable':return r.fulfill(status=404,json={'error':'unavailable'})
     if path=='/v0/process/events' and not cursor and fixture['first_unavailable']:return r.fulfill(status=404,json={'error':'unavailable'})
     if path=='/v0/process/events' and cursor and fixture['fail_next']:return r.fulfill(status=404,json={'error':'unavailable'})
     rows,view,fmt,next_value=(process,'a'*32,'hids.process.history-view/1','p2') if path=='/v0/process/events' else (events,'b'*32,'hids.m4.history-view/1','e2') if path=='/v0/history/events' else (findings,'b'*32,'hids.m4.history-view/1','f2')
     size=1 if path.endswith('findings') else 20;offset=size if cursor else 0
     value=dict(format=fmt,view_id=view,items=rows[offset:offset+size],next_cursor=next_value if offset+size<len(rows) else None)
     if fixture['bad_row'] and path=='/v0/history/events':value['items']=[{}]
     if fixture['fault_family']==path and fixture['page_fault']=='invalid':value['items']=[{}]
    elif path.startswith('/v0/process/events/'):
     item=next(v for v in process if v['event_id']==path.rsplit('/',1)[-1]);value=dict(event_id=item['event_id'],received_at=stamp,historical_interval=dict(incomplete=True),envelope=dict(source='synthetic',native=dict(what='PROC_EVENT_EXEC',tgid=item['pid'],tid=item['tid'],parent=None,timestamp_ns='18446744073709551615'),normalized=dict(event=dict(action='exec')),timestamps=dict(observed_at=stamp,activity_wall_time=None)))
    elif path=='/v0/source-status':
     value=dict(format='hids.source-status/1',checked_at=stamp,valid_for_seconds=30,snapshot_only=True,sample_age_seconds=29,stale=False,sources=[dict(id=name,label=label,selected=False,preflight='eligible' if name=='proc_lifecycle' else 'blocked' if name=='audit_exec' else 'unsupported',state='stopped' if name=='proc_lifecycle' else 'unknown' if name=='audit_exec' else 'unsupported',delivery='unconfirmed',gap=None,capacity=None) for name,label in [('audit_exec','Audit execution'),('journal_auth','Authentication logs'),('proc_lifecycle','Process lifecycle')]])
    elif path=='/v0/auth/logout':value=dict(logged_out=True)
    else:return r.abort()
    return r.fulfill(json=value)
   context.route('**/*',route)
   context.add_init_script('''(()=>{const real=window.fetch.bind(window);window.hidsDelayPage=false;window.hidsDelayDetail=false;window.hidsWaiting=false;window.fetch=async(...args)=>{const r=await real(...args),url=String(args[0]);if(window.hidsDelayPage&&url.startsWith('/v0/process/events?')||window.hidsDelayDetail&&url.startsWith('/v0/process/events/')){window.hidsDelayPage=false;window.hidsDelayDetail=false;const raw=await r.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(raw,{status:r.status,headers:r.headers});}return r;};})();''')
   page=context.new_page();page.set_default_timeout(10000)
   stage='legacy_authorization';page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('process-event')).to_have_count(20)
   checks['legacy_scope_no_status_request']=requests.count('/v0/source-status')==0 and page.get_by_role('link',name='Collection status',exact=True).count()==0
   stage='all_family_page_recovery'
   for path,nav_name,test_id,head,first_count,last_count in [('/v0/process/events','process events pages','process-event','process-activity',20,5),('/v0/history/events','Audit events pages','event','audit-history',20,1),('/v0/history/findings','findings pages','finding','saved-findings',1,1)]:
    for fault in ('unavailable','invalid'):
     fixture.update(fault_family=path,page_fault=fault);page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');nav=page.get_by_role('navigation',name=nav_name,exact=True);rows=page.get_by_test_id(test_id);expect(nav.get_by_role('button',name='Retry this page',exact=True)).to_be_visible();expect(nav.get_by_role('alert')).to_contain_text('unavailable');expect(rows).to_have_count(0)
     failed=page_requests[-1] if page_requests[-1].startswith(path+'?') else next(v for v in reversed(page_requests) if v.startswith(path+'?'));auths=requests.count('/v0/auth/redeem');fixture['page_fault']='none';nav.get_by_role('button',name='Retry this page',exact=True).focus();page.keyboard.press('Enter');expect(rows).to_have_count(first_count);expect(page.locator('#'+head)).to_be_focused();assert next(v for v in reversed(page_requests) if v.startswith(path+'?'))==failed and requests.count('/v0/auth/redeem')==auths
     fixture['page_fault']=fault;nav.get_by_role('button',name='Next '+nav_name[:-6],exact=True).click();expect(nav.get_by_role('alert')).to_contain_text('Still showing page 1');expect(rows).to_have_count(first_count);failed=next(v for v in reversed(page_requests) if v.startswith(path+'?'));fixture['page_fault']='none';nav.get_by_role('button',name='Retry this page',exact=True).click();expect(nav).to_contain_text('Page 2');expect(rows).to_have_count(last_count);assert next(v for v in reversed(page_requests) if v.startswith(path+'?'))==failed and requests.count('/v0/auth/redeem')==auths
   fixture.update(fault_family=None,page_fault='none');page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('process-event')).to_have_count(20);checks['all_three_families_retry_first_and_continuation_without_new_authorization']=True;checks['failed_legacy_pages_keep_identified_previous_records']=True;navigation_start_requests=requests.count('/v0/process/events')
   stage='keyboard_skip';page.keyboard.press('Tab');expect(page.get_by_role('link',name='Skip to saved activity',exact=True)).to_be_focused();page.keyboard.press('Enter');expect(page.locator('#process-activity')).to_be_focused();checks['keyboard_skip_and_heading_focus']=True
   page.evaluate('window.scrollTo(0,0)');expect(page.get_by_test_id('counts')).to_be_in_viewport();checks['saved_counts_on_first_screen']=True
   checks['activity_before_explanations']=page.locator('#process-activity').evaluate("e=>!!(e.compareDocumentPosition(document.getElementById('source-guide')) & Node.DOCUMENT_POSITION_FOLLOWING)")
   stage='source_guidance';page.get_by_role('link',name='How to use sources',exact=True).click();expect(page.locator('#source-guide')).to_be_focused();checks['static_guidance_without_controls']=page.get_by_text('This browser cannot save source choices',exact=False).count()==1 and page.locator('#source-guide').locator('..').get_by_role('button').count()==0
   guide=page.locator('#source-guide').locator('..');expect(guide).to_contain_text('Menu 10 separately prepares a future interval');expect(guide).to_contain_text('menu 11 opens a fresh findings snapshot');expect(guide).to_contain_text('Evaluation is manual');expect(guide).not_to_contain_text('No authentication detector');checks['manual_ssh_watchpoint_guidance_current']=True
   instructions=guide.locator('details.source-instructions');expect(instructions).not_to_have_attribute('open','');instructions.locator('summary').focus();page.keyboard.press('Enter');expect(instructions).to_have_attribute('open','');expect(guide.get_by_text('Evaluation is manual',exact=False)).to_be_visible();page.keyboard.press('Enter');expect(instructions).not_to_have_attribute('open','');checks['source_instructions_keyboard_disclosure']=True
   stage='next_previous';page.get_by_role('button',name='Next process events',exact=True).focus();page.keyboard.press('Enter');expect(page.get_by_test_id('process-event')).to_have_count(5);expect(page.locator('#process-activity')).to_be_focused();checks['next_page_and_focus']=True
   expect(page.get_by_role('navigation',name='process events pages')).to_contain_text('Snapshot rows 21–25')
   page.get_by_role('button',name='Previous process events',exact=True).click();expect(page.get_by_test_id('process-event')).to_have_count(20);expect(page.locator('#process-activity')).to_be_focused();checks['previous_page_returns_without_cache']=requests.count('/v0/process/events')==navigation_start_requests+2
   stage='independent_families';page.get_by_role('button',name='Next Audit events',exact=True).click();expect(page.get_by_test_id('event')).to_have_count(1);expect(page.locator('#audit-history')).to_be_focused()
   page.get_by_role('button',name='Next findings',exact=True).click();expect(page.get_by_test_id('finding')).to_have_count(1);expect(page.locator('#saved-findings')).to_be_focused();checks['separate_family_and_short_pages']=True
   stage='page_failure';fixture['fail_next']=True;page.get_by_role('button',name='Next process events',exact=True).click();expect(page.get_by_role('navigation',name='process events pages').get_by_role('alert')).to_contain_text('Still showing page 1');expect(page.get_by_test_id('process-event')).to_have_count(20);expect(page.get_by_test_id('status')).to_have_text('Authorized');checks['page_failure_preserves_current_and_other_history']=True;fixture['fail_next']=False
   stage='late_detail';page.evaluate('window.hidsDelayDetail=true;window.hidsWaiting=false');page.get_by_test_id('process-event').first.click();page.wait_for_function('window.hidsWaiting===true')
   page.get_by_role('button',name='Next process events',exact=True).click();expect(page.get_by_test_id('process-event')).to_have_count(5);page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);expect(page.get_by_test_id('detail')).to_have_count(0);expect(page.locator('#process-activity')).to_be_focused();checks['late_detail_cannot_reopen_after_page_change']=True
   stage='newer_navigation_focus';page.get_by_role('button',name='Previous process events',exact=True).click();expect(page.get_by_test_id('process-event')).to_have_count(20)
   page.evaluate('window.hidsDelayPage=true;window.hidsWaiting=false');page.get_by_role('button',name='Next process events',exact=True).click();page.wait_for_function('window.hidsWaiting===true');page.get_by_role('link',name='How to use sources',exact=True).click();expect(page.locator('#source-guide')).to_be_focused();page.evaluate('window.hidsRelease()');expect(page.get_by_test_id('process-event')).to_have_count(5);expect(page.locator('#source-guide')).to_be_focused();checks['late_page_does_not_steal_newer_section_focus']=True
   stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");checks['two_hundred_percent_text_narrow_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   page.get_by_test_id('process-event').first.click();expect(page.get_by_test_id('detail')).to_be_focused();page.get_by_role('button',name='Back to selected row',exact=True).click();expect(page.get_by_test_id('process-event').first).to_be_focused();checks['enlarged_text_detail_return_focus']=True
   page.screenshot(path=str(work/'navigation-narrow.png'),full_page=False)
   page.evaluate("document.documentElement.style.fontSize=''");page.set_viewport_size(dict(width=1100,height=800));page.get_by_role('button',name='Previous process events',exact=True).click();expect(page.get_by_test_id('process-event')).to_have_count(20)
   stage='logout_pending_page';page.evaluate('window.hidsDelayPage=true;window.hidsWaiting=false');page.get_by_role('button',name='Next process events',exact=True).click();page.wait_for_function('window.hidsWaiting===true');expect(page.get_by_role('button',name='Next process events',exact=True)).to_be_disabled()
   page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(page.get_by_test_id('status')).to_be_focused();page.evaluate('window.hidsRelease()');page.wait_for_timeout(100)
   checks['logout_clears_paging_and_late_response']=page.get_by_test_id('process-event').count()==0 and page.get_by_test_id('event').count()==0 and page.get_by_role('navigation',name='Dashboard sections').count()==0
   stage='first_page_unavailable';fixture['first_unavailable']=True;page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_role('navigation',name='process events pages').get_by_role('alert')).to_contain_text('No page has loaded');expect(page.get_by_test_id('event')).to_have_count(20)
   checks['unavailable_not_empty_and_independent_history']=page.get_by_text('No process events in this snapshot.',exact=True).count()==0 and page.get_by_role('navigation',name='process events pages').get_by_role('button',name='Retry this page',exact=True).count()==1;fixture['first_unavailable']=False
   stage='malformed_row';fixture['bad_row']=True;page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('process-event')).to_have_count(20);expect(page.get_by_role('navigation',name='Audit events pages').get_by_text('This page could not be loaded.',exact=False)).to_be_visible();checks['malformed_row_does_not_crash_dashboard']=page.get_by_test_id('event').count()==0;fixture['bad_row']=False
   stage='inspection_scope';fixture['scope']='dashboard:inspect';page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('source-status-preview')).to_be_visible();page.get_by_role('link',name='Collection status',exact=True).click();expect(page.locator('#collection-status')).to_be_focused()
   expect(page.get_by_test_id('collection-banner')).to_have_text('Status stale — check again',timeout=5000);checks['status_still_expires_without_refresh']=requests.count('/v0/source-status')==1
   stage='server_expiry';fixture['expire']=True;page.get_by_role('button',name='Next process events',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(page.get_by_test_id('status')).to_be_focused();checks['server_denial_clears_navigation_and_rows']=page.get_by_test_id('process-event').count()==0 and page.get_by_test_id('source-status-preview').count()==0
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
