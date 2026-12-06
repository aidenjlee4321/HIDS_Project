"""CE-3A intercepted synthetic UI; no listeners, OS collection or native records."""
import argparse,json,os,shutil,sys,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.getuid()!=0
    sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/unit')]
    import dev
    from test_investigation_view import fixture
    from api.investigation_view import InvestigationView,PREFIX
    dev.verify(ROOT,a.expected_manifest);process,context=fixture(change=lambda v,r:v['cause'].update(tid=43) if r['ordinal']==25 else v['cause'].update(event_id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa') if r['ordinal']==24 else None);process.truncated=True;view=InvestigationView(process,context);partial=InvestigationView(process,None)
    work=Path(tempfile.mkdtemp(prefix='investigation-browser.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
    checks={};stage='setup';browser=None;requests=[];mode=dict(scope='dashboard:read',denied=False,partial=False,fail_page=False,detail_fault='none')
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
            def route(r):
                url=urlsplit(r.request.url);path=url.path
                if url.netloc!='hids-investigation.invalid':return r.abort()
                requests.append(path);current=partial if mode['partial'] else view
                if path=='/':return r.fulfill(path=str(a.assets/'dashboard.html'),content_type='text/html')
                if path.startswith('/assets/'):
                    file=a.assets/path.lstrip('/');assert file.resolve().is_relative_to(a.assets)
                    return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
                if path=='/v0/auth/redeem':return r.fulfill(json=dict(token='B'*43,scope=mode['scope'],idle_seconds=300,absolute_seconds=1800))
                if path=='/v0/auth/logout':return r.fulfill(json=dict(logged_out=True))
                if path=='/v0/dashboard':return r.fulfill(json=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',**({'investigation':dict(available=True,snapshot=current.summary())} if mode['scope']=='process-investigation:read' else {'process':dict(available=False),'history':dict(available=False)})))
                if not path.startswith(PREFIX):return r.fulfill(status=404,json=dict(error='unavailable'))
                if mode['fail_page'] and path in (PREFIX+'/events',PREFIX+'/page'):return r.fulfill(status=404,json=dict(error='unavailable'))
                if mode['denied']:return r.fulfill(status=403,json=dict(error='denied'))
                parts=path[len(PREFIX):].strip('/').split('/');token='B'*43
                if path==PREFIX:value=current.summary()
                elif parts==['page']:value=current.continuation(token,url.query[7:])
                elif len(parts)==1:value=current.page(parts[0],token,url.query[7:] if url.query else None)
                elif len(parts)==2:value=current.detail(parts[0],parts[1],token)
                elif parts[0]=='events' and parts[2]=='samples':value=current.page('event-samples',token,key=parts[1])
                elif parts[0]=='groups' and parts[2]=='events':value=current.page('group-events',token,key=current.group_number(parts[1],token))
                else:return r.fulfill(status=404,json=dict(error='unavailable'))
                if len(parts)==2 and parts[0]=='samples':
                    e=value['envelope'];fault=mode['detail_fault']
                    if fault=='identity':e['sample_id']='ffffffff-ffff-4fff-8fff-ffffffffffff'
                    if fault=='witness':e['witness']['before_ticks']={'invalid':'shape'}
                    if fault=='uid':e['fields']['real_uid']['value']={'invalid':'shape'}
                    if fault=='cause':e['cause']['pid']={'invalid':'shape'}
                    if fault=='state':e['fields']['executable']['state']='__proto__'
                    if fault=='withheld':e['outcome']='changed'
                    if fault=='overflow':e['timing']['begin_ns']='18446744073709551616'
                return r.fulfill(json=value)
            browser.route('**/*',route)
            browser.add_init_script('''(()=>{const real=window.fetch.bind(window);window.hidsDelay=false;window.hidsWaiting=false;window.hidsDelayPage=false;window.hidsPageWaiting=false;window.fetch=async(...args)=>{const r=await real(...args);if(window.hidsDelayPage&&String(args[0]).startsWith('/v0/process-investigation/page?')){const text=await r.text();window.hidsPageWaiting=true;await new Promise(resolve=>window.hidsReleasePage=resolve);return new Response(text,{status:r.status,headers:r.headers});}if(window.hidsDelay&&/^\\/v0\\/process-investigation\\/events\\/[^/]+$/.test(String(args[0]))){const text=await r.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(text,{status:r.status,headers:r.headers});}return r;};})();''')
            page=browser.new_page();page.set_default_timeout(10000)
            def open_session():page.goto('https://hids-investigation.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized')
            open_session();checks['old_scope_no_investigation_ui_or_fetch']=page.locator('#process-observations').count()==0 and not any(x.startswith(PREFIX) for x in requests)
            mode['scope']='process-investigation:read';open_session();section=page.get_by_role('region',name='Process observations',exact=True);expect(section.get_by_text('Lifecycle observations',exact=True)).to_be_visible();expect(section).to_contain_text('frozen separately');expect(section).to_contain_text('Snapshot shortened');expect(section).to_contain_text('Optional context sampling can stop when its time or resource limits are exceeded');checks['fresh_scope_separate_ordering_and_truncation']=True;guide=section.get_by_text('How to load newer records',exact=True);guide.click();expect(section).to_contain_text('Open process observations workspace');expect(section).to_contain_text('Previous and Next browse this frozen snapshot');guide.click();times=section.get_by_text('What these times mean',exact=True);times.click();expect(section).to_contain_text('not activity time or confirmation that disk commit finished');times.click();checks['frozen_view_refresh_and_time_roles_are_explained']=True
            stage='initial_page_retry';mode['fail_page']=True;open_session();rows=section.get_by_role('region',name='Lifecycle observations',exact=True);nav=rows.get_by_role('navigation',name='Lifecycle observation pages',exact=True)
            expect(rows).to_contain_text('This page is unavailable');expect(nav).to_contain_text('Page unavailable');expect(rows.locator('ul button')).to_have_count(0)
            retry=nav.get_by_role('button',name='Retry this page',exact=True);expect(retry).to_be_enabled();mode['fail_page']=False;retry.focus();page.keyboard.press('Enter');expect(nav).to_contain_text('Page 1');expect(rows.get_by_role('heading',name='Lifecycle observations',exact=True)).to_be_focused();expect(page.get_by_test_id('status')).to_have_text('Authorized');checks['initial_unavailable_page_retries_with_same_authorization']=True
            stage='continuation_retry';mode['fail_page']=True;nav.get_by_role('button',name='Next lifecycle observations',exact=True).click();expect(nav).to_contain_text('Page unavailable');expect(rows.locator('ul button')).to_have_count(0);expect(nav.get_by_role('button',name='Next lifecycle observations',exact=True)).to_be_disabled();mode['fail_page']=False;nav.get_by_role('button',name='Retry this page',exact=True).click();expect(nav).to_contain_text('Page 2');expect(rows.locator('ul button')).to_have_count(5);checks['failed_continuation_retries_exact_page_without_stale_rows']=True
            nav.get_by_role('button',name='Previous lifecycle observations',exact=True).click();expect(nav).to_contain_text('Page 1')
            stage='late_detail_after_paging';page.evaluate('window.hidsDelay=true;window.hidsWaiting=false');section.get_by_role('button',name='Inspect fork · Reported PID 41 · TID 42',exact=True).first.click();page.wait_for_function('window.hidsWaiting===true');first_nav=section.get_by_role('navigation',name='Lifecycle observation pages',exact=True);first_nav.get_by_role('button',name='Next lifecycle observations',exact=True).click();expect(first_nav).to_contain_text('Page 2');page.evaluate('window.hidsRelease();window.hidsDelay=false');page.wait_for_timeout(100);expect(page.get_by_role('region',name='Selected investigation record',exact=True)).to_have_count(0);checks['paging_cancels_older_detail_selection']=True;first_nav.get_by_role('button',name='Previous lifecycle observations',exact=True).click();expect(first_nav).to_contain_text('Page 1')
            stage='late_page_focus';page.evaluate('window.hidsDelayPage=true');first_nav.get_by_role('button',name='Next lifecycle observations',exact=True).click();page.wait_for_function('window.hidsPageWaiting===true');logout=page.get_by_role('button',name='Log out',exact=True);logout.focus();page.evaluate('window.hidsReleasePage();window.hidsDelayPage=false');expect(first_nav).to_contain_text('Page 2');expect(logout).to_be_focused();checks['delayed_page_preserves_newer_keyboard_focus']=True;first_nav.get_by_role('button',name='Previous lifecycle observations',exact=True).click();expect(first_nav).to_contain_text('Page 1')
            stage='event_without_sample';section.get_by_role('region',name='Lifecycle observations',exact=True).locator('ul button').first.click();empty_panel=page.get_by_role('region',name='Selected investigation record',exact=True);expect(empty_panel).to_contain_text('This does not tell us whether a lookup ran or why a sample is missing');empty_panel.get_by_role('button',name='Back to selected row',exact=True).click();checks['missing_sample_does_not_infer_lookup_cause']=True
            stage='timeline_pages';nav=section.get_by_role('navigation',name='Lifecycle observation pages',exact=True);buttons=section.locator(':scope > section').first.locator('ul button');expect(buttons).to_have_count(20);nav.get_by_role('button',name='Next lifecycle observations',exact=True).click();expect(buttons).to_have_count(5);expect(nav.get_by_role('button',name='Next lifecycle observations',exact=True)).to_be_disabled();checks['bounded_timeline_pages']=True
            stage='event_dossier';row=buttons.last;row.focus();page.keyboard.press('Enter');panel=page.get_by_role('region',name='Selected investigation record',exact=True);expect(panel).to_be_focused();expect(panel).to_contain_text('18446744073709551615');expect(panel).to_contain_text('Reported process / thread');expect(panel).to_contain_text('Activity wall time');checks['keyboard_event_and_lossless_time_roles']=True
            samples=panel.locator('ul button');expect(samples).to_have_count(20);samples.first.focus();page.keyboard.press('Enter');expect(panel).to_contain_text('Historical event association: Unverified');expect(panel).to_contain_text('\\xff\\x0a\\x1b');expect(panel).to_contain_text('Sampled real numeric UID');expect(panel).to_contain_text('Sample received by HIDS');expect(panel).to_contain_text('Monotonic sampling duration');checks['sample_card_and_hostile_bytes_are_not_actors']=page.locator('img').count()==0 and not page.evaluate('window.hidsInjected===true')
            panel.get_by_role('button',name='Back to prior observation',exact=True).click();expect(panel).to_be_focused();panel.get_by_role('button',name='Back to selected row',exact=True).click();expect(row).to_be_focused();checks['nested_and_row_focus_return']=True
            stage='invalid_sample_details';section.get_by_role('button',name='All included samples',exact=True).click();all_samples=section.get_by_role('region',name='Context observations',exact=True);sample_buttons=all_samples.locator('ul button');expect(sample_buttons).to_have_count(20);auths=requests.count('/v0/auth/redeem')
            for fault in ('identity','witness','uid','cause','state','withheld','overflow'):
                mode['detail_fault']=fault;sample_buttons.first.click();expect(section.get_by_text('This view could not be opened,',exact=False)).to_be_visible();expect(panel).to_have_count(0);expect(sample_buttons).to_have_count(20);expect(page.get_by_test_id('status')).to_have_text('Authorized')
                mode['detail_fault']='none';sample_buttons.first.focus();page.keyboard.press('Enter');expect(panel).to_be_focused();expect(panel).to_contain_text('Historical event association: Unverified');panel.get_by_role('button',name='Back to selected row',exact=True).click();expect(sample_buttons.first).to_be_focused()
            assert requests.count('/v0/auth/redeem')==auths;checks['shared_sample_validation_rejects_malformed_details_and_recovers_without_new_authority']=True
            stage='numbers';section.get_by_role('button',name='Reported PIDs',exact=True).click();section.get_by_role('button',name='Browse reported PID 41 · 25 observations',exact=True).click();expect(panel).to_contain_text('same PID may have been reused');expect(panel.get_by_role('navigation',name='Reported PID observation pages')).to_be_visible();checks['number_navigation_does_not_create_identity']=True
            stage='parent_facts';section.get_by_role('button',name='Reported parent numbers',exact=True).click();expect(section).to_contain_text('Reported parent TGID 29 / TID 30');expect(section).to_contain_text('No matching observations in this snapshot');checks['reported_parent_fields_not_entity_edges']=True
            stage='unlinked';section.get_by_role('button',name='Unlinked samples',exact=True).click();expect(section.get_by_text('No exact match for the requesting event in this snapshot.',exact=True)).to_have_count(2);unlinked=section.get_by_role('region',name='Unlinked request observations',exact=True);unlinked.locator('ul button').first.click();expect(panel).to_contain_text('No exact match for the requesting event in this snapshot.');expect(panel.get_by_role('button',name='Open requesting event',exact=True)).to_have_count(0);panel.get_by_role('button',name='Back to selected row',exact=True).click();checks['absent_and_mismatched_requests_use_neutral_wording']=True
            stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");section.get_by_role('button',name='Saved events',exact=True).click();expect(section.get_by_role('navigation',name='Lifecycle observation pages')).to_be_visible();expect(section.get_by_role('button',name='Saved events',exact=True)).to_have_attribute('aria-pressed','true');checks['narrow_200_percent_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth');checks['selected_list_has_visible_text_indicator']=section.get_by_role('button',name='Saved events',exact=True).evaluate("e=>getComputedStyle(e).textDecorationLine.includes('underline')");page.set_viewport_size(dict(width=320,height=800));checks['320_pixel_200_percent_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            stage='late_logout';page.evaluate('window.hidsDelay=true;window.hidsWaiting=false');section.get_by_role('button',name='Inspect fork · Reported PID 41 · TID 42',exact=True).first.click();page.wait_for_function('window.hidsWaiting===true');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(page.get_by_test_id('status')).to_be_focused();page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);checks['late_response_cannot_restore_after_logout']=page.get_by_role('region',name='Selected investigation record').count()==0 and page.locator('#process-observations').count()==0
            stage='partial';mode['partial']=True;open_session();expect(section).to_contain_text('Context: Unavailable / Unknown');expect(section).to_contain_text('Context records unavailable in this snapshot');section.get_by_role('button',name='All included samples',exact=True).click();expect(section).to_contain_text('These records are unavailable in this snapshot');expect(section).not_to_contain_text('No matching retained records');checks['unavailable_context_preserves_lifecycle_without_false_zero']=True
            stage='denied';mode['denied']=True;page.goto('https://hids-investigation.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Locked');checks['route_denial_locks_exclusive_session']=True
            assert all(checks.values());report=dict(result='passed',synthetic_only=True,checks=checks)
    except Exception as exc:
        import traceback
        report=dict(result='failed',synthetic_only=True,checks=checks,stage=stage,error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc())
    finally:
        if browser:
            try:browser.close()
            except Exception:pass  # Playwright's context manager already stopped it.
        if home.exists():shutil.rmtree(home)
        (work/'report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(report=str(work/'report.json'),**report)));return int(report['result']!='passed')
if __name__=='__main__':raise SystemExit(main())
