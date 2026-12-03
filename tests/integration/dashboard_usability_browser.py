"""Synthetic intercepted-response UI regression; no listeners or HIDS data reads."""
from pathlib import Path
import json,tempfile,os,shutil,sys,argparse,base64
ROOT=Path(__file__).resolve().parents[2]
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);parser.add_argument('--assets',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
assert os.getuid()!=0
sys.path.insert(0,str(ROOT/'scripts'));import dev;dev.verify(ROOT,args.expected_manifest)
work=Path(tempfile.mkdtemp(prefix='ui-button-check.',dir=dev.private_dir(args.output.absolute())));assets=args.assets;home=work/'home';home.mkdir(mode=0o700)
process=[dict(event_id='11000000-0000-4000-8000-%012d'%n,action='exec',pid=n+10,tid=n+10,observed_at='2026-11-14T12:00:00.000000Z') for n in range(6)]
process[0]['action']='exit';process[1].update(action='exit',tid=12)
events=[dict(event_id='%064d'%n,exe_preview=dict(text='/synthetic/program',truncated=False),pid=n+20,evaluation_state='unevaluated',imported_at='2026-11-14T12:00:00.000000Z') for n in range(19)]
finding=dict(finding_id='f'*64,event_id=events[0]['event_id'],rule_id='synthetic.rule',revision='1',created_at='2026-11-14T12:00:00.000000Z',explanation='Authorized administration and scripts can match.',matched_values=dict(euid=0,success=True),rule=dict(profile='linux.audit.aarch64.string/1',all_of=[dict(field='euid',eq=0),dict(field='success',eq=True)]))
summary=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',process=dict(available=True,snapshot=dict(counts=dict(events=6),view_loaded_at='2026-11-14T12:00:00.000000Z')),history=dict(available=True,snapshot=dict(counts=dict(events=19,findings=1),view_loaded_at='2026-11-14T12:00:00.000000Z')))
checks={};report={};context=None;mode=dict(evaluation='unevaluated')
try:
 with sync_playwright() as p:
  context=p.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=750),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
  def route(r):
   u=urlsplit(r.request.url)
   if u.netloc!='hids-ui.invalid':return r.abort()
   path=u.path
   if path=='/':return r.fulfill(path=str(assets/'dashboard.html'),content_type='text/html')
   if path.startswith('/assets/'):
    file=assets/path.lstrip('/');assert file.resolve().is_relative_to(assets)
    return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
   if path=='/v0/auth/redeem':v=dict(token='B'*43,scope='dashboard:read',absolute_seconds=1800,idle_seconds=300)
   elif path=='/v0/dashboard':v=summary
   elif path=='/v0/process/events':v=dict(format='hids.process.history-view/1',view_id='a'*32,items=process,next_cursor=None)
   elif path=='/v0/history/events':v=dict(format='hids.m4.history-view/1',view_id='b'*32,items=events,next_cursor=None)
   elif path=='/v0/history/findings':v=dict(format='hids.m4.history-view/1',view_id='b'*32,items=[finding],next_cursor=None)
   elif path.startswith('/v0/process/events/'):
    item=next(row for row in process if row['event_id']==path.rsplit('/',1)[-1]);v=dict(event_id=item['event_id'],received_at=item['observed_at'],historical_interval=dict(incomplete=True),envelope=dict(source='synthetic',native=dict(what='PROC_EVENT_EXIT' if item['action']=='exit' else 'PROC_EVENT_EXEC',tgid=item['pid'],tid=item['tid'],parent=None,timestamp_ns='18446744073709551615'),normalized=dict(event=dict(action=item['action'])),timestamps=dict(observed_at=item['observed_at'],activity_wall_time=None)))
   elif path.startswith('/v0/history/events/'):
    v=dict(native_identity='synthetic',event_id=path.rsplit('/',1)[-1],imported_at='2026-11-14T12:00:00.000000Z',evaluation_state=mode['evaluation'],metadata=dict(profile=None,received_at='2026-11-14T12:00:00.000000Z'),evaluations=[] if mode['evaluation']=='unevaluated' else [dict(rule_id='synthetic.rule',revision='1',state=mode['evaluation'],reason={'pending':None,'matched':'all_predicates_equal','no_match':'predicate_not_equal','unable':'source_profile_unavailable','error':'evaluation_failed'}[mode['evaluation']],evaluated_at=None if mode['evaluation']=='pending' else '2026-11-14T12:00:00.000000Z')],execution=dict(auid=None,session=None,pid=20,ppid=1,uid=1000,euid=1000,success=True,exe_base64=base64.b64encode(b'/synthetic/<img src=x onerror=window.hidsInjected=true>\x1b\xe2\x80\xae\xff').decode()))
   elif path.startswith('/v0/history/findings/'):v=finding
   elif path=='/v0/auth/logout':v=dict(logged_out=True)
   else:return r.abort()
   return r.fulfill(json=v)
  context.add_init_script('''(()=>{const real=window.fetch.bind(window);window.hidsDelay=false;window.hidsWaiting=false;window.fetch=async(...args)=>{const r=await real(...args);if(window.hidsDelay&&String(args[0]).startsWith('/v0/process/events/')){window.hidsDelay=false;const text=await r.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(text,{status:r.status,headers:r.headers});}return r;};})();''')
  context.route('**/*',route);page=context.new_page();page.set_default_timeout(10000);page.goto('https://hids-ui.invalid/#grant='+'A'*43)
  expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('event')).to_have_count(19)
  page.get_by_test_id('process-event').first.click();expect(page.get_by_test_id('detail')).to_be_attached()
  expect(page.get_by_test_id('readable-detail')).to_be_visible();expect(page.get_by_test_id('readable-detail')).to_contain_text('Process leader exited')
  expect(page.get_by_test_id('detail')).to_be_focused();focused_on_load=True
  checks['raw_record_collapsed_by_default']=not page.get_by_test_id('technical-record').evaluate('(e)=>e.open')
  checks['thread_exit_not_whole_process_claim']= 'does not establish that every thread' in page.get_by_test_id('readable-detail').inner_text()
  page.get_by_test_id('technical-record').locator('summary').click();expect(page.get_by_test_id('detail').locator('pre')).to_be_visible();expect(page.get_by_test_id('detail').locator('pre')).to_contain_text('18446744073709551615');checks['lossless_raw_record_available']=True
  page.get_by_test_id('technical-record').locator('summary').click()
  # Expanding/collapsing raw details may move the section border a few pixels
  # through browser scroll anchoring. The named heading is the visibility target.
  metrics=page.get_by_test_id('detail').get_by_role('heading',name='Selected record',exact=True).evaluate('(e)=>({top:e.getBoundingClientRect().top,bottom:e.getBoundingClientRect().bottom,viewport:innerHeight,scroll:scrollY})')
  checks['click_loaded_detail']=True;checks['detail_heading_visible']=0<=metrics['top'] and metrics['bottom']<=metrics['viewport'];checks['detail_receives_keyboard_focus']=focused_on_load;report['after_process_click']=metrics
  page.get_by_test_id('detail').screenshot(path=str(work/'readable-desktop.png'))
  page.get_by_role('button',name='Back to selected row',exact=True).click();expect(page.get_by_test_id('detail')).to_have_count(0);checks['back_returns_keyboard_focus']=page.get_by_test_id('process-event').first.evaluate('(e)=>document.activeElement===e')
  page.get_by_test_id('event').first.click();expect(page.get_by_test_id('detail').locator('pre')).to_contain_text('native_identity');checks['audit_button_loads']=True
  checks['untrusted_program_text_not_html']=page.locator('img').count()==0 and page.evaluate('window.hidsInjected!==true') and '\\xff' in page.get_by_test_id('readable-detail').inner_text()
  checks['audit_outcome_readable']='Not evaluated' in page.get_by_test_id('readable-detail').inner_text()
  page.get_by_test_id('finding').click();expect(page.get_by_test_id('detail').locator('pre')).to_contain_text('finding_id');checks['finding_button_loads']=True
  checks['finding_is_condition_not_verdict']='does not establish malicious activity' in page.get_by_test_id('readable-detail').inner_text() and 'Condition matched' in page.get_by_test_id('readable-detail').inner_text()
  comparison=page.get_by_test_id('match-comparison');expect(comparison).to_contain_text('Recorded match value');expect(comparison).to_contain_text('Reported success');checks['observed_match_values_distinct_from_required']=comparison.locator('section').count()==2
  page.get_by_role('button',name='Back to selected row',exact=True).click();finding.pop('matched_values');page.get_by_test_id('finding').click();expect(page.get_by_test_id('match-comparison').get_by_text('Not recorded',exact=True)).to_have_count(2);checks['missing_match_values_not_inferred']=True;finding['matched_values']=dict(euid=0,success=True)
  page.get_by_role('button',name='Triggering event',exact=True).click();expect(page.get_by_test_id('detail').locator('pre')).to_contain_text('native_identity');checks['trigger_button_loads']=True
  page.get_by_test_id('readable-detail').get_by_text('Recorded evaluation and field limits',exact=True).click();expect(page.get_by_test_id('readable-detail')).to_contain_text('No rule was selected');expect(page.get_by_test_id('readable-detail')).to_contain_text('does not identify why');checks['unevaluated_and_profile_absence_explained']=True
  expect(page.get_by_test_id('audit-identity-context')).to_contain_text('cause is not recorded');checks['missing_login_identity_has_no_invented_cause']=True
  for state,meaning in [('pending','has not completed'),('matched','All configured predicates'),('no_match','At least one configured predicate'),('unable','collector-profile evidence was unavailable'),('error','underlying cause is not recorded')]:
   mode['evaluation']=state;page.get_by_test_id('event').first.click();page.get_by_test_id('readable-detail').get_by_text('Recorded evaluation and field limits',exact=True).click();expect(page.get_by_test_id('readable-detail')).to_contain_text(meaning)
  checks['each_recorded_evaluation_reason_explained']=True;mode['evaluation']='unevaluated'
  page.get_by_test_id('process-event').nth(2).click();expect(page.get_by_test_id('parent-context')).to_contain_text('does not include a parent process ID');page.get_by_test_id('readable-detail').get_by_text('Historical capture evidence for this interval',exact=True).click();expect(page.get_by_test_id('readable-detail')).to_contain_text('not current collection health');expect(page.get_by_test_id('readable-detail')).to_contain_text('Not recorded');checks['parent_and_historical_unknowns_not_fabricated']=True
  # Keep the previous result pending in the browser, then choose another row.
  page.evaluate('window.hidsDelay=true')
  page.get_by_test_id('process-event').first.click();page.wait_for_function('window.hidsWaiting===true')
  page.get_by_test_id('process-event').nth(1).click();expect(page.get_by_test_id('detail').locator('pre')).to_contain_text(process[1]['event_id'])
  page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);expect(page.get_by_test_id('detail').locator('pre')).to_contain_text(process[1]['event_id']);checks['last_selection_wins']=True
  expect(page.get_by_test_id('readable-detail')).to_contain_text('Thread exited');checks['thread_label_readable']=True
  checks['observation_label_clear']=page.get_by_text('Observed by HIDS:',exact=False).count()==6 and page.get_by_text('activity time: unavailable',exact=False).count()==0
  page.set_viewport_size(dict(width=375,height=780));page.get_by_test_id('process-event').first.click();expect(page.get_by_test_id('readable-detail')).to_be_visible()
  checks['narrow_window_no_horizontal_scroll']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.get_by_test_id('detail').screenshot(path=str(work/'readable-narrow.png'))
  page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['logout_works']=True
except Exception as exc:report['error_type']=type(exc).__name__;report['error_operation']=str(exc).split(':',1)[0][:80]
finally:
 if context:
  try:context.close()
  except Exception:pass
 shutil.rmtree(home);report['checks']=checks;report['passed']=all(checks.values()) and 'error_type' not in report;dev.verify(ROOT,args.expected_manifest);(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))

raise SystemExit(0 if report["passed"] else 1)
