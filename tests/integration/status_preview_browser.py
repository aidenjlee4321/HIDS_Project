"""Synthetic status UI only: intercept every request; no listener or real data."""
import argparse,json,os,shutil,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect

a=argparse.ArgumentParser();a.add_argument('--assets',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();assert os.getuid()!=0
work=Path(tempfile.mkdtemp(prefix='status-preview.',dir=args.output));work.chmod(0o700);home=work/'home';home.mkdir(mode=0o700);checks={};report={}
try:
 with sync_playwright() as p:
  context=p.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
  try:
   def route(r):
    u=urlsplit(r.request.url)
    if u.netloc!='hids-status.invalid':return r.abort()
    if u.path=='/':return r.fulfill(path=str(args.assets/'status-preview.html'),content_type='text/html')
    path=args.assets/u.path.lstrip('/')
    if not u.path.startswith('/assets/') or not path.resolve().is_relative_to(args.assets.resolve()):return r.abort()
    return r.fulfill(path=str(path),content_type='text/javascript' if path.suffix=='.js' else 'text/css')
   context.route('**/*',route);page=context.new_page();page.set_default_timeout(10000);page.goto('https://hids-status.invalid/')
   banner=page.get_by_test_id('collection-banner');expect(banner).to_contain_text('stopped');checks['stopped_not_healthy']=True
   page.get_by_test_id('case-activation_required').click();expect(banner).to_contain_text('need activation');checks['selection_not_authority']=True
   page.get_by_test_id('case-delivery_unconfirmed').click();expect(banner).to_contain_text('not yet confirmed');checks['active_not_delivery']=True
   page.get_by_test_id('case-receiving').click();expect(banner).to_have_text('Event delivery observed');expect(page.get_by_test_id('source-status-preview')).to_contain_text('does not establish complete capture');checks['delivery_not_completeness']=True
   page.get_by_role('button',name='Make sample stale',exact=True).click();expect(banner).to_contain_text('stale');expect(page.get_by_test_id('source-status-preview')).not_to_contain_text('Delivery was observed');checks['stale_hides_current_claim']=True
   page.get_by_test_id('case-receiving').click();page.get_by_role('button',name='Simulate invalid clock',exact=True).click();expect(banner).to_contain_text('stale');checks['invalid_age_is_stale']=True
   for name,text in [('gap','gap was reported'),('capacity','capacity limit was reported'),('unknown','Monitoring not confirmed')]:
    page.get_by_test_id('case-'+name).click();expect(page.get_by_test_id('source-status-preview')).to_contain_text(text)
   checks['gap_capacity_unknown_distinct']=True
   page.get_by_test_id('case-starting').click();expect(page.get_by_test_id('source-status-preview')).to_contain_text('Starting');page.get_by_test_id('case-stopping').click();expect(page.get_by_test_id('source-status-preview')).to_contain_text('Stopping');checks['transitions_distinct']=True
   expect(page.get_by_test_id('source-status-preview')).to_contain_text('Not supported in this build');checks['unsupported_visible']=True
   page.get_by_test_id('case-all_unsupported').click();expect(banner).to_contain_text('No supported sources');checks['all_unsupported_not_stopped']=True
   page.get_by_test_id('case-stopped').focus();page.keyboard.press('Enter');expect(banner).to_contain_text('stopped');checks['keyboard_selection']=True
   page.screenshot(path=str(work/'preview-desktop.png'),full_page=True)
   page.set_viewport_size(dict(width=375,height=800));checks['narrow_no_horizontal_scroll']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'preview-narrow.png'),full_page=True)
   checks['no_collection_control_or_secret_input']=page.locator('input[type=password]').count()==0 and page.get_by_role('button',name='Start collection',exact=True).count()==0
  finally:context.close()
except Exception as exc:report['error_type']=type(exc).__name__;report['error_operation']=str(exc).split(':',1)[0][:80]
finally:
 shutil.rmtree(home);report['checks']=checks;report['passed']=bool(checks) and all(checks.values()) and 'error_type' not in report;(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
raise SystemExit(0 if report['passed'] else 1)
