"""Ordinary-user installed HTTPS status UI acceptance; private pipe bootstrap.

No TLS bypass, intercepted responses, source access, or credentials in reports.
The caller explicitly prepares a new root-authorized status session first.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect

def main():
 assert os.getuid()!=0
 bootstrap=json.loads(sys.stdin.readline());assert set(bootstrap)=={'url','certificate'}
 work=Path(sys.argv[1]);home=Path(tempfile.mkdtemp(prefix='status-browser.',dir=work));checks={};report={};context=None;stage='browser_setup'
 try:
  nss=home/'.local/share/pki/nssdb';nss.mkdir(parents=True,mode=0o700);cert=home/'leaf.pem';cert.write_text(bootstrap['certificate'])
  for args in (['-N','--empty-password'],['-A','-n','hids-localhost-leaf','-t','P,,','-i',str(cert)]):subprocess.run(['/usr/bin/certutil',*args,'-d','sql:'+str(nss)],capture_output=True,timeout=5,check=True)
  with sync_playwright() as p:
   context=p.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
   context.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).netloc=='127.0.0.1:18765' else r.abort())
   page=context.new_page();page.set_default_timeout(10000);requests=[]
   page.on('request',lambda r:requests.append(urlsplit(r.url).path))
   stage='authorization';page.goto(bootstrap['url']);bootstrap.clear()
   expect(page.get_by_test_id('status')).to_have_text('Authorized')
   panel=page.get_by_test_id('source-status-preview');expect(panel).to_be_visible()
   expect(panel.get_by_role('heading',name='Collection status')).to_be_visible()
   stage='fresh_status';expect(panel.get_by_test_id('collection-banner')).to_have_text('Monitoring is not fully assessed')
   checks['actual_tls_authorized_status_panel']=True
   checks['no_start_stop_controls']=panel.get_by_role('button').count()==0
   checks['fixed_three_sources']=panel.get_by_role('heading',level=3).count()==3
   ssh_source=panel.locator('li').filter(has=page.get_by_role('heading',name='Authentication logs',exact=True));expect(ssh_source).to_contain_text('Optional SSH journal messages from the supported local profile.');expect(ssh_source).to_contain_text('Explicit source selection and START are required.');expect(ssh_source).to_contain_text('Other authentication logs are not covered');expect(ssh_source).not_to_contain_text('No deployed');checks['ssh_support_and_selection_limits_accurate']=True
   guide=page.locator('#source-guide').locator('..');expect(guide).to_contain_text('Menu 10 separately prepares a future interval');expect(guide).to_contain_text('menu 11 opens a fresh findings snapshot');expect(guide).to_contain_text('does not establish a password check or attack');checks['manual_watchpoint_guidance_accurate']=True
   checks['fresh_sample_no_delivery_claim']=panel.get_by_text('This sample does not confirm current event delivery.',exact=True).count()==3
   stage='retained_history';expect(page.get_by_test_id('process-event')).to_have_count(6);expect(page.get_by_test_id('event')).to_have_count(19);expect(page.get_by_test_id('finding')).to_have_count(1)
   checks['retained_history_usable_with_status']=True
   page.set_viewport_size(dict(width=375,height=800));checks['narrow_no_horizontal_overflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   stage='keyboard_navigation';page.get_by_test_id('process-event').first.focus();page.keyboard.press('Enter');expect(page.get_by_test_id('detail')).to_be_focused()
   page.get_by_role('button',name='Back to selected row',exact=True).click();checks['keyboard_history_navigation']=page.get_by_test_id('process-event').first.evaluate('(e)=>document.activeElement===e')
   if page.get_by_test_id('search-process').count():
    stage='actual_search';group=page.get_by_test_id('search-process');group.get_by_role('button',name='Apply Process activity filters',exact=True).click();expect(group.get_by_test_id('search-count')).to_contain_text('6 matches in 6')
    group.get_by_label('Process ID',exact=True).fill('2147483647');group.get_by_role('button',name='Apply Process activity filters',exact=True).click();expect(group.get_by_text('No matching records',exact=False)).to_be_visible()
    group.get_by_role('button',name='Clear Process activity filters',exact=True).click();expect(group.get_by_test_id('search-count')).to_contain_text('6 matches in 6')
    for family,total,label in [('events',19,'Audit execution events'),('findings',1,'Findings')]:
     target=page.get_by_test_id('search-'+family);target.get_by_role('button',name='Apply '+label+' filters',exact=True).click();expect(target.get_by_test_id('search-count')).to_contain_text(str(total)+' matches in '+str(total))
    checks['bounded_search_works']=True
   if page.locator('#ssh-history').count():
    stage='actual_ssh';ssh=page.get_by_role('region',name='SSH journal messages');rows=ssh.locator('ul button');expect(rows.first).to_be_visible();rows.first.focus();page.keyboard.press('Enter');detail=ssh.locator('.selected-detail');expect(detail).to_be_focused();expect(detail.get_by_text('Journal realtime · microseconds',exact=True)).to_be_visible()
    detail.get_by_role('button',name='Back to SSH row',exact=True).click();expect(rows.first).to_be_focused();checks['bounded_ssh_works']=True
   if page.locator('#ssh-findings').count():
    stage='actual_ssh_findings';findings=page.get_by_role('region',name='SSH informational findings');rows=findings.get_by_test_id('ssh-finding');expect(rows).to_have_count(1);page.get_by_role('navigation',name='Dashboard sections').get_by_role('link',name='SSH findings',exact=True).click();expect(page.locator('#ssh-findings')).to_be_focused();expect(rows.first).to_contain_text('Finding 1:');checks['ssh_finding_shortcut_and_context']=True;rows.first.focus();page.keyboard.press('Enter');detail=findings.locator('.selected-detail');expect(detail).to_be_focused();expect(detail).to_contain_text('does not establish a password check or malicious intent')
    detail.get_by_role('button',name='Triggering SSH entry',exact=True).click();expect(detail.get_by_role('region',name='Triggering SSH entry')).to_be_visible();expect(detail.locator('pre').first).to_contain_text('Invalid user');detail.get_by_role('button',name='Back to SSH finding row',exact=True).click();expect(rows.first).to_be_focused();checks['bounded_ssh_findings_work']=True
   stage='finding_explanation';page.get_by_test_id('finding').click();expect(page.get_by_test_id('match-comparison')).to_be_visible();expect(page.get_by_test_id('match-comparison').locator('section')).to_have_count(3);page.get_by_test_id('readable-detail').get_by_text('How to interpret this finding',exact=True).click();expect(page.get_by_test_id('readable-detail')).to_contain_text('legitimate uses can meet the same condition');checks['stored_finding_values_and_limits_readable']=True
   stage='stale_timer';expect(panel.get_by_test_id('collection-banner')).to_have_text('Status stale — check again',timeout=35000)
   checks['real_browser_timer_marks_stale']=panel.get_by_text('Current state unknown',exact=True).count()==3
   checks['no_background_status_refresh']=requests.count('/v0/source-status')==1
   page.get_by_test_id('process-event').first.click();expect(page.get_by_test_id('readable-detail')).to_be_visible();checks['stale_status_does_not_block_history']=True
   stage='logout';page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(panel).to_have_count(0)
   checks['logout_removes_status_and_history']=page.get_by_test_id('process-event').count()==0 and page.get_by_test_id('detail').count()==0
 except BaseException as exc:
  import traceback
  (work/'failure.txt').write_text(traceback.format_exc());report['error_type']=type(exc).__name__;report['stage']=stage
 finally:
  bootstrap.clear()
  # Leaving sync_playwright already closes its browser. Cleanup must not mask
  # the original acceptance failure with an event-loop-closed exception.
  if context:
   try:context.close()
   except Exception:pass
  shutil.rmtree(home)
  report.update(checks=checks,passed=bool(checks) and all(checks.values()) and 'error_type' not in report)
  (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
 return int(not report['passed'])
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
