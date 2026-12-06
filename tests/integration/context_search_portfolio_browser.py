"""Private synthetic portfolio captures of explicitly pinned assets; no live records.

All document/API/assets requests are intercepted. This demonstrates rendering,
not HTTPS authorization, a live backend, native capture or human acceptance.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
STAMP = '2026-12-01T10:00:00.000000Z'


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--expected-manifest', required=True)
    parser.add_argument('--package-version', required=True)
    parser.add_argument('--assets', type=Path, required=True); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert re.fullmatch(r'0\.1\.0~dev[0-9]{8}\.[0-9]{1,4}', args.package_version)
    assert os.getuid() != 0 and os.getuid() == os.geteuid()
    fields = dict(line.split(':', 1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    assert fields['NoNewPrivs'].strip() == '1' and all(int(fields[k], 16) == 0 for k in ('CapInh', 'CapPrm', 'CapEff', 'CapBnd', 'CapAmb'))
    sys.path[:0] = [str(ROOT), str(ROOT/'scripts'), str(ROOT/'tests/unit')]
    import dev
    from test_investigation_view import fixture, rewrite
    from engine.ingestion import context_contract as contract
    from api.investigation_view import InvestigationView, PREFIX
    from api.investigation_search import PATH as SEARCH, page as search_page
    dev.verify(ROOT, args.expected_manifest)
    assert args.assets.is_absolute() and args.assets.resolve() == args.assets
    def process_values(rows):
        for index, row in enumerate(rows['events']):
            event = contract.c.decode(row['envelope'].encode())
            event['event_id'] = f'{index+1:08x}-1111-4111-8111-111111111111'
            event['normalized']['event'].update(id=event['event_id'], created=STAMP)
            event['timestamps']['observed_at'] = STAMP
            event['native'].update(cpu=0, connector_sequence=index+1, timestamp_ns='1200000000')
            if event['native']['native_exit_status'] is not None: event['native']['native_exit_status'] = 0
            rewrite(row, event); row.update(event_id=event['event_id'], observed_at=STAMP, received_at='2026-12-01T10:00:00.000100Z')
    def sample_values(value, row):
        value['fields'].update(executable=dict(state='observed', value=contract.executable_value(b'/demo/example-helper')),
                               real_uid=dict(state='observed', value=1000), effective_uid=dict(state='observed', value=1000))
        value['timing'].update(end_ns='1000500001', end_at='2026-12-01T10:00:00.000501Z')
        value['witness'].update(before_ticks='120000', after_ticks='120000')
        if row['ordinal'] == 2: value['fields']['real_uid']['value'] = 1001
        if row['ordinal'] == 3:
            value['fields']['executable'] = dict(state='denied', value=None)
            value['fields']['real_uid'] = dict(state='denied', value=None)
        if row['ordinal'] == 4: value['cause']['tid'] = 43
    process, context = fixture(events=4, samples=4, process_change=process_values, change=sample_values)
    context.truncated = True
    view = InvestigationView(process, context)
    work = Path(tempfile.mkdtemp(prefix='context-search-portfolio.', dir=dev.private_dir(args.output.absolute())))
    home = work/'home'; home.mkdir(mode=0o700); checks = {}; images = []; browser = None; requests = []; mode = {'locked': False}
    report = dict(result='running', synthetic_only=True, package_assets=args.package_version, source_manifest=args.expected_manifest)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch_persistent_context(str(home/'profile'), executable_path='/opt/hids-browser/chrome', headless=True,
                chromium_sandbox=True, viewport=dict(width=1280, height=900), env=dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home/'.local/share'), XDG_CONFIG_HOME=str(home/'.config'), XDG_CACHE_HOME=str(home/'.cache')))
            def route(r):
                url = urlsplit(r.request.url); path = url.path
                if url.netloc != 'hids-portfolio.invalid': return r.abort()
                requests.append(path); current = view
                if path == '/': return r.fulfill(path=str(args.assets/'dashboard.html'), content_type='text/html')
                if path.startswith('/assets/'):
                    file = args.assets/path.lstrip('/'); assert file.resolve().is_relative_to(args.assets)
                    return r.fulfill(path=str(file), content_type='text/javascript' if file.suffix=='.js' else 'text/css')
                if path == '/v0/auth/redeem': return r.fulfill(json=dict(token='B'*43, scope='process-investigation:search', idle_seconds=300, absolute_seconds=1800))
                if path == '/v0/auth/logout': return r.fulfill(json=dict(logged_out=True))
                if path == '/v0/dashboard': return r.fulfill(json=dict(format='hids.dashboard-view/1', history_only=True, monitoring_status='not_assessed', investigation=dict(available=True, snapshot=current.summary())))
                if not path.startswith(PREFIX): return r.fulfill(status=404, json=dict(error='unavailable'))
                parts = path[len(PREFIX):].strip('/').split('/'); token = 'B'*43
                if path == SEARCH: value = search_page(current, token, url.query.encode('ascii'))
                elif path == PREFIX: value = current.summary()
                elif len(parts)==1: value = current.page(parts[0], token)
                elif len(parts)==2: value = current.detail(parts[0], parts[1], token)
                elif parts[0]=='events' and parts[2]=='samples': value = current.page('event-samples', token, key=parts[1])
                else: return r.fulfill(status=404, json=dict(error='unavailable'))
                return r.fulfill(json=value)
            browser.route('**/*', route)
            page = browser.new_page(); page.set_default_timeout(10000)
            def open_view():
                page.goto('https://hids-portfolio.invalid/#grant='+'A'*43)
                expect(page.get_by_test_id('status')).to_have_text('Authorized')
                assert 'grant=' not in page.url
            def capture(name, subject, caption):
                path = work/(name+'.png'); subject.screenshot(path=str(path))
                images.append(dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), caption=caption, synthetic_only=True))
            open_view(); workspace = page.get_by_role('region', name='Process observations', exact=True)
            workspace.get_by_role('button', name='Search included samples', exact=True).click()
            section = page.get_by_role('region', name='Search included context observations', exact=True)
            expect(section).to_contain_text('4 matching samples out of 4 included samples')
            expect(section).to_contain_text('shortened to its limits')
            capture('01-synthetic-search-snapshot', section, f'Actual {args.package_version} UI, entirely fictional data: all four included samples, applied filters, bounded/truncated snapshot and no actor or safety verdict. Rendering only; not native capture or authentication proof.')
            checks['included_slice_and_truncation_visible'] = True
            real = section.get_by_label('Sampled real UID', exact=True)
            executable = section.get_by_label('Executable availability', exact=True)
            real.fill('1000'); executable.select_option('observed')
            section.get_by_role('button', name='Apply sample filters', exact=True).click()
            expect(section).to_contain_text('2 matching samples out of 4 included samples')
            expect(section).to_contain_text('Applied filters: Executable availability: Observed during sampling; Sampled real UID: 1000')
            capture('02-synthetic-observed-uid-filter', section, 'Fictional same-sample AND match: observed UID1000 and observed executable availability. Counts cover this frozen slice, not other disk history or process lifetimes.')
            checks['observed_uid_and_executable_state_and_counts'] = True
            section.get_by_role('button', name='Clear sample filters', exact=True).click()
            executable.select_option('denied'); section.get_by_role('button', name='Apply sample filters', exact=True).click()
            expect(section).to_contain_text('1 matching samples out of 4 included samples')
            capture('03-synthetic-unavailable-filter', section, 'Fictional permission-denied executable state is searchable; unavailable information is not an attack indication or the numeric value zero.')
            row = section.locator('ul button').first; row.focus(); page.keyboard.press('Enter')
            panel = page.get_by_role('region', name='Selected investigation record', exact=True)
            expect(panel).to_be_focused(); expect(panel).to_contain_text('Historical event association: Unverified')
            expect(panel).to_contain_text('Read permission denied')
            capture('04-synthetic-unavailable-detail', panel, 'Fictional sample detail: denied executable and real UID, separately observed effective UID, unverified historical association and distinct sampling/receipt times.')
            panel.get_by_role('button', name='Back to selected row', exact=True).click(); expect(row).to_be_focused()
            checks['keyboard_detail_missing_values_and_focus_return'] = True
            real.fill('0'); section.get_by_role('button', name='Apply sample filters', exact=True).click()
            expect(section).to_contain_text('0 matching samples out of 4 included samples')
            expect(section).to_contain_text('does not establish absence of activity')
            capture('05-synthetic-zero-is-not-unavailable', section, 'Fictional UID0 plus denied-executable query has no match: a denied real UID cannot equal zero. No-match is not a safety or collection-completeness verdict.')
            checks['unavailable_not_zero_and_no_match_not_safety'] = True
            page.get_by_role('button', name='Log out', exact=True).click(); expect(page.get_by_test_id('status')).to_have_text('Locked'); expect(workspace).to_have_count(0)
            capture('06-synthetic-locked', page, 'Fictional logout rendering removes filters and results. Scoped authentication is tested separately; this image does not prove it.')
            checks.update(logout_removes_filters_and_results=True, only_intercepted_routes_used=all(p.startswith(('/v0/', '/assets/')) or p=='/' for p in requests), six_private_captures=len(images)==6)
            assert all(checks.values()); report.update(result='passed', checks=checks, images=images)
    except Exception as exc:
        import traceback
        (work/'failure.txt').write_text(traceback.format_exc()); report.update(result='failed', error_type=type(exc).__name__, checks=checks, images=images)
    finally:
        if browser:
            try: browser.close()
            except Exception: pass
        if home.exists(): shutil.rmtree(home)
        (work/'report.json').write_text(json.dumps(report, indent=2))
    dev.verify(ROOT, args.expected_manifest)
    print(json.dumps(dict(report=str(work/'report.json'), **report)))
    return int(report['result']!='passed')


if __name__=='__main__': raise SystemExit(main())
