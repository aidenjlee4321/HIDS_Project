"""Read-only installed observation UI, ordinary sandboxed browser, private stdin."""
import json,os,shutil,subprocess,sys,tempfile
from pathlib import Path


def main():
    assert os.getuid()!=0 and os.getuid()==os.geteuid()
    fields=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    assert fields['NoNewPrivs'].strip()=='1' and all(int(fields[k],16)==0 for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb'))
    command=json.loads(sys.stdin.buffer.readline(65537))
    assert set(command)=={'url','certificate','view','pid','event_id'}
    assert command['view'] in ('context','investigation') and command['url'].startswith('https://127.0.0.1:18765/#grant=')
    sys.path.insert(0,'/opt/hids-ce3a-lab/tools/python-site')
    from playwright.sync_api import sync_playwright,expect
    home=Path(tempfile.mkdtemp(prefix='hids-observation-browser.'));checks={};browser=None;stage='trust'
    try:
        nss=home/'.local/share/pki/nssdb';nss.mkdir(parents=True,mode=0o700)
        cert=home/'leaf.pem';cert.write_text(command['certificate']);cert.chmod(0o600)
        for args in (['-N','--empty-password'],['-A','-n','hids-localhost-leaf','-t','P,,','-i',str(cert)]):
            subprocess.run(['/usr/bin/certutil',*args,'-d','sql:'+str(nss)],check=True,capture_output=True,timeout=5)
        with sync_playwright() as pw:
            browser=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(PATH='/usr/bin:/bin',HOME=str(home),LANG='C.UTF-8',XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
            page=browser.new_page();page.set_default_timeout(15000);page.goto(command['url'])
            expect(page.get_by_test_id('status')).to_have_text('Authorized');checks['real_leaf_https_and_fresh_authorization']=True
            name='Process observations' if command['view']=='investigation' else 'Sampled process context'
            section=page.get_by_role('region',name=name,exact=True)
            stage='guide';guide=section.get_by_text('How to load newer records',exact=True);guide.focus();page.keyboard.press('Enter')
            expect(section).to_contain_text('Previous and Next browse this frozen snapshot')
            expect(section).to_contain_text('Viewing starts no collection');assert guide.evaluate('e=>e.parentElement.open');page.keyboard.press('Enter');assert not guide.evaluate('e=>e.parentElement.open');checks['keyboard_reopening_guide']=True
            stage='record'
            if command['view']=='investigation':
                label='Inspect fork · Reported PID '+str(command['pid'])+' · TID '+str(command['pid'])
                row=section.get_by_role('button',name=label,exact=True)
                nav=section.get_by_role('navigation',name='Lifecycle observation pages',exact=True)
                expect(nav).to_contain_text('Page 1')
                for index in range(7):
                    if row.count():break
                    next_button=nav.get_by_role('button',name='Next lifecycle observations',exact=True)
                    if next_button.is_disabled():break
                    next_button.click();expect(nav).to_contain_text('Page '+str(index+2));expect(nav).not_to_have_attribute('aria-busy','true')
                expect(row).to_have_count(1);row.focus();page.keyboard.press('Enter')
                panel=page.get_by_role('region',name='Selected investigation record',exact=True)
                expect(panel).to_be_focused();expect(panel).to_contain_text(command['event_id']);expect(panel).to_contain_text('Activity wall time')
                checks['retained_exact_event_and_unknown_activity_time']=True
                samples=panel.locator('ul button');expect(samples.first).to_be_visible();samples.first.focus();page.keyboard.press('Enter')
                expect(panel).to_contain_text('Sample received by HIDS');expect(panel).to_contain_text('Monotonic sampling duration');expect(panel).to_contain_text('Historical event association: Unverified')
                checks['sample_time_roles_and_unverified_association']=True
                panel.get_by_role('button',name='Back to prior observation',exact=True).click();expect(panel).to_be_focused()
                panel.get_by_role('button',name='Back to selected row',exact=True).click();expect(row).to_be_focused();checks['nested_keyboard_return_focus']=True
            else:
                expect(section).to_contain_text('Snapshot loaded:');buttons=section.locator('ul button');expect(buttons.first).to_be_visible()
                labels=buttons.all_text_contents();assert len(set(labels))==len(labels)
                row=buttons.first;row.focus();page.keyboard.press('Enter')
                panel=page.get_by_role('region',name='Selected sampled context',exact=True)
                expect(panel).to_be_focused();expect(panel).to_contain_text('Sample received by HIDS');expect(panel).to_contain_text('Monotonic sampling duration');expect(panel).to_contain_text('Historical event association: Unverified')
                checks['distinct_rows_snapshot_and_sample_receipt_labels']=True
                panel.get_by_role('button',name='Back to sample row',exact=True).click();expect(row).to_be_focused();checks['sample_keyboard_return_focus']=True
            stage='contrast'
            checks['visible_text_contrast_at_least_4_5']=page.evaluate('''()=>{
              const rgb=s=>s.match(/[\\d.]+/g).map(Number);
              const lum=v=>v.slice(0,3).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
              const visible=[...document.querySelectorAll('main p,main button,main dt,main dd,main summary')].filter(e=>e.getClientRects().length);
              return visible.length>0&&visible.every(e=>{let parent=e,bg;while(parent){bg=rgb(getComputedStyle(parent).backgroundColor);if(bg.length===3||bg[3]===1)break;parent=parent.parentElement;}if(!parent)return false;const a=lum(rgb(getComputedStyle(e).color)),b=lum(bg);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)>=4.5;});
            }''')
            stage='reflow';page.evaluate("document.documentElement.style.fontSize='200%'")
            for width in (375,320):
                page.set_viewport_size(dict(width=width,height=800));row.focus();page.keyboard.press('Enter');expect(panel).to_be_focused()
                back=panel.get_by_role('button',name='Back to selected row' if command['view']=='investigation' else 'Back to sample row',exact=True)
                assert all(element.evaluate('e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth;}') for element in (panel.get_by_role('heading').first,back))
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                back.focus();page.keyboard.press('Enter');expect(row).to_be_focused()
            checks['375_and_320_pixels_double_text_reflow']=True
            checks['enlarged_detail_heading_and_back_stay_visible']=True
            stage='logout';logout=page.get_by_role('button',name='Log out',exact=True)
            # Use real keyboard traversal: programmatic focus after a pointer
            # click deliberately does not always match browser :focus-visible.
            for _ in range(160):
                if logout.evaluate('e=>e===document.activeElement'):break
                page.keyboard.press('Shift+Tab')
            else:raise AssertionError('keyboard_logout_unreachable')
            checks['visible_keyboard_focus']=logout.evaluate("e=>getComputedStyle(e).outlineStyle!=='none'&&parseFloat(getComputedStyle(e).outlineWidth)>=2")
            page.keyboard.press('Enter');expect(page.get_by_test_id('status')).to_have_text('Locked');expect(page.get_by_test_id('status')).to_be_focused();expect(section).to_have_count(0)
            checks['keyboard_logout_clears_protected_ui_and_returns_focus']=True
            assert all(checks.values());report=dict(result='passed',view=command['view'],checks=checks)
    except Exception as exc:
        import traceback
        lines=[frame.lineno for frame in traceback.extract_tb(exc.__traceback__) if frame.filename==__file__]
        report=dict(result='failed',view=command['view'],checks=checks,stage=stage,error_type=type(exc).__name__,failed_line=lines[-1] if lines else None)
    finally:
        command.clear()
        if browser:
            try:browser.close()
            except Exception:pass
        shutil.rmtree(home)
    print(json.dumps(report));return int(report['result']!='passed')


if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
