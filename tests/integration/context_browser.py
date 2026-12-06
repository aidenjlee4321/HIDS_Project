"""Synthetic intercepted UI acceptance; no listeners, OS sampling or real data."""
import argparse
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
    parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);parser.add_argument('--assets',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    assert os.getuid()!=0
    sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/unit')]
    import dev
    from test_context_view import rows
    from api.context_view import ContextView
    dev.verify(ROOT,args.expected_manifest);raw,selected=rows();view=ContextView(raw,selected,mode='synthetic')
    work=Path(tempfile.mkdtemp(prefix='context-browser.',dir=dev.private_dir(args.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
    checks={};report={};context=None;requests=[];page_requests=[];mode=dict(scope='dashboard:read',summary_failed=False,unavailable=False,denied=False,page_fault='none',detail_fault='none');stage='setup'
    try:
        with sync_playwright() as pw:
            context=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
            def route(r):
                url=urlsplit(r.request.url);path=url.path
                if url.netloc!='hids-context.invalid':return r.abort()
                requests.append(path)
                if path=='/':return r.fulfill(path=str(args.assets/'dashboard.html'),content_type='text/html')
                if path.startswith('/assets/'):
                    file=args.assets/path.lstrip('/');assert file.resolve().is_relative_to(args.assets)
                    return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
                if path=='/v0/auth/redeem':return r.fulfill(json=dict(token='B'*43,scope=mode['scope'],idle_seconds=300,absolute_seconds=1800))
                if path=='/v0/auth/logout':return r.fulfill(json=dict(logged_out=True))
                if path=='/v0/dashboard':return r.fulfill(json=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',**({'context':dict(available=True,snapshot=view.summary())} if mode['scope']=='process-context:read' else {'process':dict(available=False),'history':dict(available=False)})))
                if path.startswith('/v0/process-context'):
                    if mode['denied']:return r.fulfill(status=403,json=dict(error='denied'))
                    if mode['unavailable'] or path=='/v0/process-context' and mode['summary_failed']:return r.fulfill(status=404,json=dict(error='unavailable'))
                    if path=='/v0/process-context':return r.fulfill(json=view.summary())
                    if path=='/v0/process-context/samples':
                     page_requests.append(path+'?'+url.query)
                     if mode['page_fault']=='unavailable':return r.fulfill(status=404,json=dict(error='unavailable'))
                     value=view.page('process-context','B'*43,url.query[7:] if url.query else None)
                     if mode['page_fault']=='invalid':value['format']='invalid'
                     return r.fulfill(json=value)
                    if path.startswith('/v0/process-context/samples/'):
                        value=view.detail('process-context',path.rsplit('/',1)[-1]);e=value['envelope'];fault=mode['detail_fault']
                        if fault=='identity':e['sample_id']='ffffffff-ffff-4fff-8fff-ffffffffffff'
                        if fault=='witness':e['witness']['before_ticks']={'invalid':'shape'}
                        if fault=='uid':e['fields']['real_uid']['value']={'invalid':'shape'}
                        if fault=='cause':e['cause']['pid']={'invalid':'shape'}
                        if fault=='state':e['fields']['executable']['state']='__proto__'
                        if fault=='withheld':e['outcome']='changed'
                        if fault=='overflow':e['timing']['begin_ns']='18446744073709551616'
                        return r.fulfill(json=value)
                return r.fulfill(status=404,json=dict(error='unavailable'))
            context.route('**/*',route)
            context.add_init_script('(()=>{const real=window.fetch.bind(window);window.hidsPageDelay=false;window.hidsPageWaiting=false;window.fetch=async(...args)=>{const response=await real(...args);if(window.hidsPageDelay&&String(args[0]).split(\'?\')[0]==="/v0/process-context/samples"){window.hidsPageDelay=false;const text=await response.text();window.hidsPageWaiting=true;await new Promise(resolve=>window.hidsPageRelease=resolve);return new Response(text,{status:response.status,headers:response.headers});}return response;};})();')
            context.add_init_script('''(()=>{const real=window.fetch.bind(window);window.hidsDelay=false;window.hidsWaiting=false;window.fetch=async(...args)=>{const r=await real(...args);if(window.hidsDelay&&String(args[0]).startsWith('/v0/process-context/samples/')){const text=await r.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(text,{status:r.status,headers:r.headers});}return r;};})();''')
            page=context.new_page();page.set_default_timeout(10000)
            def open_session():page.goto('https://hids-context.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized')
            open_session();checks['old_scope_has_no_context_ui_or_fetch']=page.locator('#sampled-context').count()==0 and not any(path.startswith('/v0/process-context') for path in requests)
            mode['scope']='process-context:read';open_session();section=page.get_by_role('region',name='Sampled process context',exact=True);buttons=section.locator('ul button');expect(buttons).to_have_count(20)
            stage='detail_validation';page_errors=[];page.on('pageerror',lambda error:page_errors.append(type(error).__name__));report['detail_fault_observations']={}
            for fault in ('identity','witness','uid','cause','state','withheld','overflow'):
                mode['detail_fault']=fault;open_session();expect(buttons).to_have_count(20);before_errors=len(page_errors);buttons.first.click();rejected=False
                try:expect(section.get_by_text('This request could not be completed.',exact=False)).to_be_visible(timeout=1500);rejected=True
                except AssertionError:pass
                report['detail_fault_observations'][fault]=dict(detail_rendered=page.get_by_role('region',name='Selected sampled context',exact=True).count()>0,page_error_seen=len(page_errors)>before_errors)
                checks['malformed_detail_'+fault+'_rejected']=rejected and buttons.count()==20 and page.get_by_test_id('status').inner_text()=='Authorized' and len(page_errors)==before_errors
                if rejected:
                    expect(buttons.first).to_be_focused();auths=requests.count('/v0/auth/redeem');mode['detail_fault']='none';buttons.first.focus();page.keyboard.press('Enter');fixed=page.get_by_role('region',name='Selected sampled context',exact=True);expect(fixed).to_be_focused();fixed.get_by_role('button',name='Back to sample row',exact=True).click();expect(buttons.first).to_be_focused();assert requests.count('/v0/auth/redeem')==auths
            mode['detail_fault']='witness';open_session();expect(buttons).to_have_count(20);page.evaluate('window.hidsDelay=true;window.hidsWaiting=false');buttons.first.click();page.wait_for_function('window.hidsWaiting===true');logout=page.get_by_role('button',name='Log out',exact=True);logout.focus();page.evaluate('window.hidsRelease();window.hidsDelay=false');
            if all(v for k,v in checks.items() if k.startswith('malformed_detail_')):
                expect(section.get_by_text('This request could not be completed.',exact=False)).to_be_visible();expect(logout).to_be_focused();checks['invalid_detail_preserves_newer_focus_and_same_session_retry']=True
            mode['detail_fault']='none';open_session();expect(buttons).to_have_count(20)
            stage='page_recovery'
            recovery_nav=section.get_by_role('navigation',name='Sampled context pages',exact=True)
            for fault in ('unavailable','invalid'):
                mode['page_fault']=fault;open_session();expect(section.get_by_role('button',name='Retry this page',exact=True)).to_be_visible();expect(section.get_by_role('alert')).to_contain_text('unavailable');expect(buttons).to_have_count(0);expect(page.get_by_test_id('status')).to_have_text('Authorized')
                request_path=page_requests[-1];auths=requests.count('/v0/auth/redeem');mode['page_fault']='none';retry=recovery_nav.get_by_role('button',name='Retry this page',exact=True);retry.focus();page.keyboard.press('Enter');expect(buttons).to_have_count(20)
                expect(page.locator('#sampled-context')).to_be_focused();assert page_requests[-1]==request_path and requests.count('/v0/auth/redeem')==auths
                mode['page_fault']=fault;recovery_nav.get_by_role('button',name='Next samples',exact=True).click();expect(section.get_by_role('alert')).to_contain_text('Still showing page 1');expect(buttons).to_have_count(20)
                request_path=page_requests[-1];mode['page_fault']='none'
                if fault=='unavailable':
                    page.set_viewport_size(dict(width=320,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(work/'context-retry-error.png'));page.evaluate("document.documentElement.style.fontSize='100%'");page.set_viewport_size(dict(width=1100,height=800));page.evaluate('window.hidsPageDelay=true;window.hidsPageWaiting=false')
                recovery_nav.get_by_role('button',name='Retry this page',exact=True).click()
                if fault=='unavailable':
                    page.wait_for_function('window.hidsPageWaiting===true');logout=page.get_by_role('button',name='Log out',exact=True);logout.focus();page.evaluate('window.hidsPageRelease()');expect(logout).to_be_focused()
                expect(buttons).to_have_count(5);assert page_requests[-1]==request_path and requests.count('/v0/auth/redeem')==auths;expect(section.get_by_role('alert')).to_have_count(0)
                recovery_nav.get_by_role('button',name='Previous samples',exact=True).click();expect(buttons).to_have_count(20)
            checks['same_session_first_and_continuation_retry']=True;checks['failed_continuation_keeps_identified_previous_page']=True;checks['retry_preserves_newer_focus_and_enlarged_reflow']=True
            stage='late_page_logout';page.evaluate('window.hidsPageDelay=true;window.hidsPageWaiting=false');recovery_nav.get_by_role('button',name='Next samples',exact=True).click();page.wait_for_function('window.hidsPageWaiting===true');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');page.evaluate('window.hidsPageRelease()');page.wait_for_timeout(100);expect(section).to_have_count(0);checks['late_page_after_logout_cannot_restore_rows']=True;open_session();expect(buttons).to_have_count(20)
            guide=section.get_by_text('How to load newer records',exact=True);guide.click();expect(section).to_contain_text('Open sampled process context');guide.click();expect(section).to_contain_text('Snapshot loaded:');checks['snapshot_load_time_and_safe_reopening_guide']=True;checks['exclusive_fresh_scope']=page.locator('#process-activity,#audit-history,#ssh-history').count()==0
            stage='hostile_bytes';expect(section).to_contain_text('\\xff\\x0a\\x1b');checks['hostile_path_remains_escaped_text']=page.locator('img').count()==0 and not page.evaluate('window.hidsInjected===true')
            stage='keyboard_detail';buttons.first.focus();page.keyboard.press('Enter');panel=page.get_by_role('region',name='Selected sampled context',exact=True);expect(panel).to_be_focused();expect(panel).to_contain_text('Historical event association: Unverified')
            expect(panel).to_contain_text('18446744073709551615');expect(panel).to_contain_text('Sample received by HIDS');expect(panel).to_contain_text('Sample recorded; check each field');checks['detail_time_uid_and_lossless_ticks']=panel.get_by_text('Sampled real numeric UID',exact=True).count()==1 and panel.get_by_text('Monotonic sampling duration',exact=True).count()==1
            panel.get_by_text('Event that requested this lookup',exact=True).click();expect(panel).to_contain_text('not a verified historical actor');checks['request_provenance_is_distinct']=True
            panel.get_by_role('button',name='Back to sample row',exact=True).click();expect(buttons.first).to_be_focused();checks['keyboard_return_focus']=True
            stage='pages';section.get_by_role('button',name='Next samples',exact=True).click();expect(buttons).to_have_count(5);expect(page.locator('#sampled-context')).to_be_focused();expect(section.get_by_role('button',name='Next samples',exact=True)).to_be_disabled();section.get_by_role('button',name='Previous samples',exact=True).click();expect(buttons).to_have_count(20);checks['bounded_bidirectional_pages']=True
            stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");buttons.first.click();expect(panel).to_be_focused();checks['narrow_zoom_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');checks['narrow_detail_heading_and_back_visible']=all(element.evaluate('e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth;}') for element in (panel.get_by_role('heading',name='Sample observation',exact=True),panel.get_by_role('button',name='Back to sample row',exact=True)));page.screenshot(path=str(work/'context-narrow.png'),full_page=False)
            stage='late_logout';panel.get_by_role('button',name='Back to sample row',exact=True).click();page.evaluate('window.hidsDelay=true');buttons.first.click();page.wait_for_function('window.hidsWaiting===true');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(page.get_by_test_id('status')).to_be_focused();page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);checks['late_detail_cannot_restore_after_logout']=page.locator('#sampled-context').count()==0
            stage='summary_failure';mode['summary_failed']=True;open_session();expect(page.get_by_text('Snapshot summary unavailable.',exact=False)).to_be_visible();expect(buttons).to_have_count(20);checks['failed_summary_marks_unknown_truncation']=True;mode['summary_failed']=False
            stage='unavailable';mode['unavailable']=True;open_session();expect(page.get_by_text('Sampled context is unavailable',exact=False)).to_be_visible();checks['unavailable_does_not_fabricate_empty_or_lock']=page.get_by_test_id('status').inner_text()=='Authorized';mode['unavailable']=False
            stage='server_denial';open_session();expect(buttons).to_have_count(20);mode['denied']=True;buttons.first.click();expect(page.get_by_test_id('status')).to_have_text('Locked');checks['server_denial_removes_sensitive_ui']=page.locator('#sampled-context').count()==0
    except BaseException as exc:
        import traceback
        (work/'failure.txt').write_text(traceback.format_exc());report.update(error_type=type(exc).__name__,stage=stage)
    finally:
        if context:
            try:context.close()
            except Exception:pass
        shutil.rmtree(home);dev.verify(ROOT,args.expected_manifest)
        report.update(checks=checks,passed=bool(checks) and all(checks.values()) and 'error_type' not in report)
        (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
    return int(not report['passed'])

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
