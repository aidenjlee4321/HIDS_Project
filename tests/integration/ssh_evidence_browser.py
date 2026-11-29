"""Synthetic R-01b browser semantics, expiry and old-scope isolation."""
import argparse,json,os,shutil,sys,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'));import dev

def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.getuid()!=0;dev.verify(ROOT,a.expected_manifest)
 w=Path(tempfile.mkdtemp(prefix='ssh-evidence-browser.',dir=dev.private_dir(a.output.absolute())));home=w/'home';home.mkdir(mode=0o700);checks={};report={};context=None;fixture=dict(scope='dashboard:ssh-evidence',unavailable=False)
 sample=dict(format='hids.ssh.capture-evidence/1',checked_at='2026-11-17T00:00:00.000000Z',valid_for_seconds=30,snapshot_only=True,delivery='reported',gap='reported',capacity='unconfirmed',sample_age_seconds=0,stale=False)
 sources=[dict(id=k,label=v,selected=False,preflight='unknown',state='unknown',delivery='unconfirmed',gap=None,capacity=None) for k,v in [('audit_exec','Audit execution'),('journal_auth','Authentication logs'),('proc_lifecycle','Process lifecycle')]]
 requests=[]
 try:
  with sync_playwright() as p:
   context=p.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
   def route(r):
    u=urlsplit(r.request.url)
    if u.netloc!='hids-ui.invalid':return r.abort()
    path=u.path;requests.append(path)
    if path=='/':return r.fulfill(path=str(a.assets/'dashboard.html'),content_type='text/html')
    if path.startswith('/assets/'):
     f=a.assets/path.lstrip('/');assert f.resolve().is_relative_to(a.assets);return r.fulfill(path=str(f),content_type='text/javascript' if f.suffix=='.js' else 'text/css')
    if path=='/v0/auth/redeem':value=dict(token='B'*43,scope=fixture['scope'],idle_seconds=300,absolute_seconds=1800)
    elif path=='/v0/dashboard':value=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',process=dict(available=False,snapshot=None),history=dict(available=False,snapshot=None))
    elif path=='/v0/source-status':value=dict(format='hids.source-status/1',checked_at=sample['checked_at'],valid_for_seconds=30,snapshot_only=True,sources=sources,sample_age_seconds=0,stale=False)
    elif path=='/v0/ssh-capture-evidence':
     if fixture['unavailable']:return r.fulfill(status=404,json=dict(error='history unavailable'))
     value=sample
    elif path=='/v0/auth/logout':value=dict(logged_out=True)
    else:return r.abort()
    return r.fulfill(json=value)
   context.route('**/*',route);page=context.new_page();page.set_default_timeout(10000);page.clock.install();page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized')
   panel=page.get_by_test_id('ssh-capture-evidence');expect(panel).to_contain_text('An SSH entry was retained since this activation began.');expect(panel).to_contain_text('A capture gap or interruption was reported since this activation began.');expect(panel).to_contain_text('Not confirmed by this sample.');checks['activation_scope_and_unknown_distinct']=True
   checks['sample_time_not_event_recency']='not when an SSH entry occurred' in panel.inner_text() and 'receiving now' not in panel.inner_text().lower()
   checks['no_controls_or_ssh_payload_rights']=panel.get_by_role('button').count()==0 and page.locator('#ssh-history').count()==0 and page.locator('#ssh-findings').count()==0 and page.get_by_test_id('search-process').count()==0
   page.get_by_role('link',name='SSH capture evidence',exact=True).focus();page.keyboard.press('Enter');expect(panel).to_be_focused();checks['keyboard_section_focus']=True
   page.set_viewport_size(dict(width=375,height=800));page.evaluate('document.documentElement.style.fontSize="200%"');checks['narrow_enlarged_text_no_overflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   page.clock.fast_forward(31000);expect(panel).to_contain_text('SSH capture evidence stale');expect(panel).not_to_contain_text('An SSH entry was retained since this activation began.');checks['stale_suppresses_positive_claims']=True;checks['no_background_evidence_fetch']=requests.count('/v0/ssh-capture-evidence')==1
   page.get_by_role('button',name='Log out',exact=True).click();expect(panel).to_have_count(0);checks['logout_removes_evidence']=True
   fixture['unavailable']=True;page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('ssh-capture-evidence')).to_contain_text('evidence unavailable');expect(page.get_by_test_id('status')).to_have_text('Authorized');checks['unavailable_does_not_lock_history_session']=True
   fixture['scope']='dashboard:inspect';before=requests.count('/v0/ssh-capture-evidence');page.goto('https://hids-ui.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('ssh-capture-evidence')).to_have_count(0);checks['old_scope_does_not_fetch_or_render_evidence']=requests.count('/v0/ssh-capture-evidence')==before
 except BaseException as e:
  import traceback
  report['error_type']=type(e).__name__; (w/'failure.txt').write_text(traceback.format_exc())
 finally:
  if context:
   try:context.close()
   except Exception:pass
  shutil.rmtree(home);dev.verify(ROOT,a.expected_manifest);report.update(checks=checks,passed=bool(checks) and all(checks.values()) and 'error_type' not in report);(w/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(w/'report.json'),**report)))
 return int(not report['passed'])
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
