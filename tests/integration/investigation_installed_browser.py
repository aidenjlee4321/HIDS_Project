"""Ordinary sandboxed browser, actual CE-3A HTTPS; private input, aggregate output."""
import json,os,shutil,subprocess,sys,tempfile
from pathlib import Path


def main():
    assert os.getuid()!=0 and os.getuid()==os.geteuid()
    fields=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    assert fields['NoNewPrivs'].strip()=='1' and all(int(fields[k],16)==0 for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb'))
    command=json.loads(sys.stdin.buffer.readline(65537));assert set(command)=={'url','certificate','pid','event_id'}
    assert command['url'].startswith('https://127.0.0.1:18765/#grant=')
    sys.path.insert(0,'/opt/hids-ce3a-lab/tools/python-site')
    from playwright.sync_api import sync_playwright,expect
    home=Path(tempfile.mkdtemp(prefix='hids-ce3a-actual-browser.'));checks={};stage='leaf_trust';browser=None
    try:
        nss=home/'.local/share/pki/nssdb';nss.mkdir(parents=True,mode=0o700)
        cert=home/'leaf.pem';cert.write_text(command['certificate']);cert.chmod(0o600)
        for args in (['-N','--empty-password'],['-A','-n','hids-localhost-leaf','-t','P,,','-i',str(cert)]):
            subprocess.run(['/usr/bin/certutil',*args,'-d','sql:'+str(nss)],check=True,capture_output=True,timeout=5)
        with sync_playwright() as pw:
            stage='launch'
            browser=pw.chromium.launch_persistent_context(str(home/'profile'),executable_path='/opt/hids-browser/chrome',headless=True,chromium_sandbox=True,viewport=dict(width=1100,height=800),env=dict(PATH='/usr/bin:/bin',HOME=str(home),LANG='C.UTF-8',XDG_DATA_HOME=str(home/'.local/share'),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache')))
            page=browser.new_page();page.set_default_timeout(15000);page.goto(command['url'])
            expect(page.get_by_test_id('status')).to_have_text('Authorized');checks['real_https_leaf_trust_and_authorization']=True
            section=page.get_by_role('region',name='Process observations',exact=True)
            stage='owned_event';label='Inspect fork · Reported PID '+str(command['pid'])+' · TID '+str(command['pid'])
            row=section.get_by_role('button',name=label,exact=True)
            nav=section.get_by_role('navigation',name='Lifecycle observation pages')
            expect(nav).to_contain_text('Page 1')
            for index in range(7):
                if row.count():break
                next_button=nav.get_by_role('button',name='Next lifecycle observations',exact=True)
                expect(nav).not_to_have_attribute('aria-busy','true')
                if next_button.is_disabled():break
                next_button.click();expect(nav).to_contain_text('Page '+str(index+2));expect(nav).not_to_have_attribute('aria-busy','true')
            expect(row).to_have_count(1);row.focus();page.keyboard.press('Enter')
            panel=page.get_by_role('region',name='Selected investigation record',exact=True)
            expect(panel).to_be_focused();expect(panel).to_contain_text(command['event_id']);expect(panel).to_contain_text('Activity wall time');checks['actual_owned_event_keyboard_dossier']=True
            stage='sample';samples=panel.locator('ul button');expect(samples.first).to_be_visible();samples.first.click()
            expect(panel).to_contain_text('Historical event association: Unverified');expect(panel).to_contain_text('Sampled real numeric UID');expect(panel).to_contain_text('Executable link · escaped bytes');checks['actual_request_sample_card_unverified']=True
            panel.get_by_role('button',name='Back to prior observation',exact=True).click();expect(panel).to_be_focused()
            stage='number';panel.get_by_role('button',name='Other observations with this reported PID',exact=True).click();expect(panel).to_contain_text('same PID may have been reused');checks['actual_number_navigation_is_not_identity']=True
            panel.get_by_role('button',name='Back to prior observation',exact=True).click();panel.get_by_role('button',name='Back to selected row',exact=True).click();expect(row).to_be_focused();checks['actual_nested_focus_return']=True
            stage='reflow';page.set_viewport_size(dict(width=375,height=800));page.evaluate("document.documentElement.style.fontSize='200%'")
            checks['actual_narrow_double_text_no_horizontal_scroll']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            stage='logout';page.get_by_role('button',name='Log out',exact=True).click();expect(page.get_by_test_id('status')).to_have_text('Locked');expect(section).to_have_count(0);checks['actual_logout_removes_record_ui']=True
            assert all(checks.values());report=dict(result='passed',checks=checks)
    except Exception as exc:
        import traceback
        frames=[frame.lineno for frame in traceback.extract_tb(exc.__traceback__) if frame.filename==__file__]
        report=dict(result='failed',checks=checks,stage=stage,error_type=type(exc).__name__,failed_line=frames[-1] if frames else None)
    finally:
        command.clear()
        if browser:
            try:browser.close()
            except Exception:pass
        shutil.rmtree(home)
    print(json.dumps(report));return int(report['result']!='passed')


if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
