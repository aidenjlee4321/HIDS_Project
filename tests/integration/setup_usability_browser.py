"""Synthetic-only source-choice UI races and accessibility; no source endpoints."""
import argparse
import copy
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert os.getuid()!=0
 sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
 import dev
 from api import setup_contract as c
 dev.verify(ROOT,a.expected_manifest)
 work=Path(tempfile.mkdtemp(prefix='setup-usability.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
 facts={name:dict(preflight='eligible' if name=='proc_lifecycle' else 'unsupported',checks=dict(installed_runtime='present',hids_collection='inactive')) for name in c.REGISTRY}
 snapshot=c.public_view(c.build_view(facts,dict(version=1,revision=8,selected=['audit_exec'],registry_sha256=c.REGISTRY_HASH)))
 fixture=dict(snapshot=snapshot,deny=False);requests=[];drafts=[];checks={};report={};context=None;stage='setup'
 try:
  with sync_playwright() as p:
   context=p.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
   def route(r):
    u=urlsplit(r.request.url)
    if u.netloc!='hids-setup.invalid':return r.abort()
    path=u.path;requests.append(path)
    if path=='/':return r.fulfill(path=str(a.assets/'setup.html'),content_type='text/html')
    if path.startswith('/assets/'):
     file=a.assets/path.lstrip('/');assert file.resolve().is_relative_to(a.assets)
     return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
    if path=='/v0/auth/redeem':value=dict(token='B'*43,scope='setup:draft',absolute_seconds=1800,idle_seconds=300)
    elif fixture['deny']:return r.fulfill(status=403,json=dict(error='denied'))
    elif path=='/v0/setup':value=fixture['snapshot']
    elif path=='/v0/setup/draft':
     drafts.append(r.request.post_data_json);value=dict(reference=('C' if len(drafts)%2 else 'D')*43,expires_seconds=60,requires_root_confirmation=True)
    elif path=='/v0/auth/logout':value=dict(ok=True)
    else:return r.abort()
    return r.fulfill(json=value)
   context.route('**/*',route)
   context.add_init_script("""(()=>{const real=fetch.bind(window);window.hidsHold=false;window.hidsWaiting=false;window.fetch=async(...args)=>{const response=await real(...args);if(window.hidsHold&&String(args[0])==='/v0/setup/draft'){const text=await response.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(text,{status:response.status,headers:response.headers});}return response;};})();""")
   page=context.new_page();page.clock.install();page.set_default_timeout(8000)
   def open_session():page.goto('https://hids-setup.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_test_id('saved-selection')).to_be_visible()
   open_session();prepare=page.get_by_role('button',name='Prepare root review',exact=True);process=page.get_by_role('checkbox',name='Process lifecycle',exact=True)
   stage='saved_and_local';expect(page.get_by_test_id('saved-selection')).to_have_text('Saved choices: Audit execution · revision 8');expect(page.get_by_test_id('local-selection')).to_contain_text('Local draft: none');expect(page.get_by_role('checkbox',name='Audit execution',exact=True)).to_be_disabled();expect(process).not_to_be_checked();checks['saved_ineligible_not_silently_replaced']=True
   checks['source_explanations_associated']=process.get_attribute('aria-describedby')=='help-proc_lifecycle' and page.get_by_role('group',name='Local choices for root review').count()==1
   process.focus();page.keyboard.press('Space');expect(process).to_be_checked();checks['keyboard_choice']=True
   stage='inflight_choice_change';page.evaluate('window.hidsHold=true;window.hidsWaiting=false');prepare.click();page.wait_for_function('window.hidsWaiting');expect(prepare).to_be_disabled();process.uncheck();page.evaluate('window.hidsRelease()');expect(prepare).to_be_enabled();expect(page.get_by_test_id('review-reference')).to_have_count(0);expect(page.get_by_test_id('review-notice')).to_contain_text('Choices changed');checks['late_review_cannot_describe_changed_choices']=len(drafts)==1 and drafts[-1]['selected']==['proc_lifecycle']
   stage='new_review';page.evaluate('window.hidsHold=false');prepare.click();heading=page.get_by_role('heading',name='Root confirmation required');expect(heading).to_be_focused();expect(page.get_by_test_id('review-reference')).to_have_text('D'*43);checks['replacement_matches_current_choices']=drafts[-1]['selected']==[]
   process.check();expect(page.get_by_test_id('review-reference')).to_have_count(0);expect(page.get_by_text('Changing boxes hides the displayed reference',exact=False)).to_be_visible();checks['edits_hide_reference_without_false_revocation_claim']=True
   stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");prepare.click();expect(heading).to_be_focused();checks['two_hundred_percent_narrow_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'setup-narrow.png'),full_page=False)
   stage='local_expiry';page.clock.fast_forward(60001);expect(page.get_by_test_id('review-reference')).to_have_count(0);expect(page.get_by_test_id('review-notice')).to_contain_text('expired');checks['expired_reference_cleared']=True
   stage='logout_inflight';page.evaluate('window.hidsHold=true;window.hidsWaiting=false');prepare.click();page.wait_for_function('window.hidsWaiting');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);checks['logout_discards_late_review']=page.get_by_test_id('setup').count()==0 and page.get_by_test_id('review-reference').count()==0;expect(page.get_by_test_id('status')).to_be_focused()
   stage='suggestions';fixture['snapshot']=copy.deepcopy(snapshot);fixture['snapshot']['confirmed']=dict(version=1,revision=0,selected=[],registry_sha256=c.REGISTRY_HASH);open_session();expect(process).to_be_checked();expect(page.get_by_text('Ready sources are suggested below.',exact=False)).to_be_visible();checks['suggestions_distinct_from_saved_consent']=True
   stage='server_denial';fixture['deny']=True;prepare.click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['denial_clears_choices_and_drafts']=page.get_by_test_id('setup').count()==0
   checks['only_existing_setup_routes']=set(requests)<=set(['/','/v0/auth/redeem','/v0/setup','/v0/setup/draft','/v0/auth/logout'])|{path for path in requests if path.startswith('/assets/')}
   checks['closed_draft_body']=all(set(v)=={'assessment_id','confirmed_revision','selected'} and len(v['selected'])<=3 for v in drafts)
 except BaseException as exc:report.update(error_type=type(exc).__name__,stage=stage)
 finally:
  if context:
   try:context.close()
   except Exception:pass
  shutil.rmtree(home);dev.verify(ROOT,a.expected_manifest);report.update(checks=checks,passed=bool(checks) and all(checks.values()) and 'error_type' not in report);(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(not report['passed'])
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
