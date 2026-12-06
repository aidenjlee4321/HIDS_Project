"""D-SEARCH intercepted fictional UI acceptance; no listeners or source reads."""
import argparse,json,os,shutil,sys,tempfile,traceback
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
    from api.investigation_search import page as search_page,PATH
    dev.verify(ROOT,a.expected_manifest)
    def change(v,row):
        if row['ordinal']==25:
            v['fields']['real_uid']=dict(state='denied',value=None)
            v['fields']['executable']=dict(state='denied',value=None)
    process,context=fixture(change=change);context.truncated=True
    view=InvestigationView(process,context);partial=InvestigationView(process,None)
    work=Path(tempfile.mkdtemp(prefix='context-search-browser.',dir=dev.private_dir(a.output.absolute())));home=work/'home';home.mkdir(mode=0o700)
    checks={};mode=dict(scope='process-investigation:search',partial=False,fault='none',redeems=0);browser=None;stage='setup'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
            def route(r):
                url=urlsplit(r.request.url);path=url.path;current=partial if mode['partial'] else view
                if url.netloc!='hids-context-search.invalid':return r.abort()
                if path=='/':return r.fulfill(path=str(a.assets/'dashboard.html'),content_type='text/html')
                if path.startswith('/assets/'):
                    file=a.assets/path.lstrip('/');assert file.resolve().is_relative_to(a.assets)
                    return r.fulfill(path=str(file),content_type='text/javascript' if file.suffix=='.js' else 'text/css')
                if path=='/v0/auth/redeem':
                    mode['redeems']+=1;return r.fulfill(json=dict(token='B'*43,scope=mode['scope'],idle_seconds=300,absolute_seconds=1800))
                if path=='/v0/auth/logout':return r.fulfill(json=dict(logged_out=True))
                if path=='/v0/dashboard':return r.fulfill(json=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',investigation=dict(available=True,snapshot=current.summary())))
                if path==PATH:
                    if mode['partial']:return r.fulfill(status=404,json=dict(error='unavailable'))
                    if mode['fault'].startswith('http'):return r.fulfill(status=int(mode['fault'][4:]),json=dict(error='synthetic-fault'))
                    if mode['fault']=='malformed':return r.fulfill(body='{broken',content_type='application/json')
                    value=search_page(current,'B'*43,url.query.encode())
                    if mode['fault']=='payload':value['matched']=129
                    return r.fulfill(json=value)
                if path==PREFIX:return r.fulfill(json=current.summary())
                parts=path[len(PREFIX):].strip('/').split('/')
                if not path.startswith(PREFIX):return r.fulfill(status=404,json=dict(error='unavailable'))
                if len(parts)==1:value=current.page(parts[0],'B'*43)
                elif len(parts)==2:value=current.detail(parts[0],parts[1],'B'*43)
                else:return r.fulfill(status=404,json=dict(error='unavailable'))
                return r.fulfill(json=value)
            browser.route('**/*',route)
            browser.add_init_script('''(()=>{const real=window.fetch.bind(window);window.hidsDelay=false;window.hidsWaiting=false;window.fetch=async(...args)=>{const r=await real(...args);if(window.hidsDelay&&String(args[0]).startsWith('/v0/process-investigation/search/samples')){window.hidsDelay=false;const text=await r.text();window.hidsWaiting=true;await new Promise(resolve=>window.hidsRelease=resolve);return new Response(text,{status:r.status,headers:r.headers});}return r;};})();''')
            page=browser.new_page();page.set_default_timeout(10000)
            def open_search():
                page.goto('https://hids-context-search.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized')
                page.get_by_role('button',name='Search included samples',exact=True).click()
            open_search();section=page.get_by_role('region',name='Search included context observations',exact=True)
            stage='all_pages';expect(section).to_contain_text('25 matching samples out of 25');expect(section.locator('ul button')).to_have_count(20)
            section.get_by_role('button',name='Next matching samples',exact=True).click();expect(section.locator('ul button')).to_have_count(5)
            checks['whole_loaded_slice_including_later_page']=True
            stage='observed_zero';section.get_by_label('Sampled real UID',exact=True).fill('0');section.get_by_role('button',name='Apply sample filters').click();expect(section).to_contain_text('24 matching samples out of 25')
            checks['denied_uid_not_zero']=True
            stage='editing_applied';section.get_by_label('Sampled real UID',exact=True).fill('7');expect(section).to_contain_text('Applied filters: Sampled real UID: 0');section.get_by_role('button',name='Apply sample filters').click();expect(section).to_contain_text('0 matching samples out of 25');expect(section).to_contain_text('does not establish absence of activity');checks['editing_and_applied_filters_distinct']=True
            stage='invalid_input';real=section.get_by_label('Sampled real UID',exact=True);real.fill('00');section.get_by_role('button',name='Apply sample filters').click()
            expect(real).to_have_attribute('aria-invalid','true');expect(section.get_by_role('alert')).to_contain_text('without spaces or leading zeroes');expect(section.get_by_role('navigation',name='Context search pages')).to_contain_text('Page —')
            expect(real).to_have_attribute('aria-describedby','context-search-help context-search-error');checks['invalid_uid_has_associated_error_without_stale_page']=True
            real.fill('');expect(real).to_have_attribute('aria-invalid','false');expect(section.get_by_role('alert')).to_have_count(0)
            stage='denied_state';section.get_by_label('Sampled real UID',exact=True).fill('');section.get_by_label('Executable availability',exact=True).select_option('denied');section.get_by_role('button',name='Apply sample filters').click();expect(section).to_contain_text('1 matching samples out of 25');section.locator('ul button').first.focus();page.keyboard.press('Enter')
            panel=page.get_by_role('region',name='Selected investigation record',exact=True);expect(panel).to_be_focused();expect(panel).to_contain_text('Read permission denied');expect(panel).to_contain_text('Historical event association: Unverified');checks['availability_filter_and_keyboard_details']=True
            expect(section).to_contain_text('Applied filters: Executable availability: Read permission denied');checks['applied_filters_use_readable_labels']=True
            stage='clear_detail';section.get_by_role('button',name='Clear sample filters').click();expect(panel).to_have_count(0);expect(section).to_contain_text('25 matching samples out of 25');checks['clear_invalidates_selected_detail']=True
            stage='late_apply';page.evaluate('window.hidsDelay=true;window.hidsWaiting=false');section.get_by_label('Sampled real UID',exact=True).fill('7');section.get_by_role('button',name='Apply sample filters').click();page.wait_for_function('window.hidsWaiting===true');section.get_by_role('button',name='Clear sample filters').click();expect(section).to_contain_text('25 matching samples out of 25');page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);expect(section).to_contain_text('25 matching samples out of 25');checks['newer_clear_supersedes_old_apply']=True
            stage='hostile_bytes';section.locator('ul button').nth(1).click();expect(panel).to_contain_text('\\xff\\x0a\\x1b');checks['hostile_values_stay_text']=page.locator('img').count()==0
            panel.get_by_role('button',name='Back to selected row').click();expect(section.locator('ul button').nth(1)).to_be_focused();expect(section.locator('ul button').nth(1)).to_have_attribute('aria-label','Inspect matching context sample, page 1, row 2');checks['distinct_sample_name_and_back_focus']=True
            expect(section.get_by_role('status')).to_have_attribute('aria-atomic','true');checks['single_atomic_search_status']=True
            stage='recoverable_search_faults'
            for fault in ('http400','http404','http500','malformed','payload'):
                mode['fault']=fault;redeems=mode['redeems'];section.get_by_role('button',name='Apply sample filters',exact=True).click();expect(section.get_by_role('alert')).to_contain_text('Search unavailable');expect(section.locator('ul button')).to_have_count(0);expect(section.get_by_role('status')).to_be_empty();expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(section.get_by_role('button',name='Next matching samples',exact=True)).to_be_disabled()
                mode['fault']='none';section.get_by_role('button',name='Apply sample filters',exact=True).click();expect(section).to_contain_text('25 matching samples out of 25');expect(section.get_by_role('alert')).to_have_count(0);assert mode['redeems']==redeems
            checks['five_search_faults_do_not_render_zero_or_require_new_authorization']=True
            stage='reflow';page.set_viewport_size(dict(width=320,height=800));page.evaluate("document.documentElement.style.fontSize='200%'");checks['320_pixel_200_percent_reflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            stage='late_logout';page.evaluate('window.hidsDelay=true;window.hidsWaiting=false');section.get_by_role('button',name='Apply sample filters').click();page.wait_for_function('window.hidsWaiting===true');page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');page.evaluate('window.hidsRelease()');page.wait_for_timeout(100);checks['logout_removes_filters_counts_and_late_results']=section.count()==0 and page.locator('#process-observations').count()==0
            stage='search_access_denied'
            for status in (401,403):
                open_search();expect(section).to_contain_text('25 matching samples out of 25');mode['fault']='http'+str(status);section.get_by_role('button',name='Apply sample filters',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(section).to_have_count(0);mode['fault']='none'
            checks['both_search_authorization_denials_clear_all_results']=True
            stage='partial';mode['partial']=True;open_search();expect(section).to_have_count(0);expect(page.get_by_text('Context records are unavailable in this snapshot. A complete search result cannot be shown.',exact=True)).to_be_visible();checks['unavailable_family_not_complete_zero']=True
            stage='old_scope';mode.update(partial=False,scope='process-investigation:read');page.goto('https://hids-context-search.invalid/#grant='+'A'*43);expect(page.get_by_test_id('status')).to_have_text('Authorized');expect(page.get_by_role('button',name='Search included samples',exact=True)).to_have_count(0);checks['old_session_has_no_search_control']=True
            checks['no_browser_persistence']=page.evaluate('localStorage.length===0&&sessionStorage.length===0&&location.search===""&&location.hash===""')
            assert all(checks.values());report=dict(result='passed',synthetic_only=True,checks=checks)
    except Exception as exc:
        report=dict(result='failed',synthetic_only=True,checks=checks,stage=stage,error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc())
    finally:
        if browser:
            try:browser.close()
            except Exception:pass
        if home.exists():shutil.rmtree(home)
        (work/'report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(report=str(work/'report.json'),**report)));return int(report['result']!='passed')


if __name__=='__main__':raise SystemExit(main())
