"""Named R-01 synthetic design scope. No real status reader, grants or deployment."""
import argparse,json,os,shutil,sys
from pathlib import Path
import dev
import m3_workflow as w

def main():
 a=argparse.ArgumentParser();a.add_argument('--expected-manifest',required=True);a.add_argument('--output',type=Path,required=True);a.add_argument('--node',type=Path,required=True);a.add_argument('--modules',type=Path,required=True);a.add_argument('--browser-python',type=Path,required=True);args=a.parse_args()
 assert sys.platform=='linux' and os.getuid()!=0
 root=Path(__file__).resolve().parents[1];dev.verify(root,args.expected_manifest);w.ROOT=root;run=w.Run(args.output,'status_preview_synthetic',args.expected_manifest);error=None
 try:
  run.phase('status_model',[sys.executable,'-B','-m','unittest','discover','-s','tests/unit','-p','test_dashboard_status_preview.py'])
  run.phase('existing_authorization',[sys.executable,'-B','-m','unittest','discover','-s','tests/unit','-p','test_combined_dashboard_http.py'])
  run.phase('status_client',[str(args.node),'--test',str(root/'tests/frontend/test_source_status.ts')])
  front=run.path/'frontend';shutil.copytree(root/'frontend',front);(front/'node_modules').symlink_to(args.modules,target_is_directory=True)
  env={'PATH':str(args.node.parent)+':'+os.environ['PATH']}
  run.phase('types',[str(args.node),str(args.modules/'typescript/bin/tsc'),'--noEmit','--project',str(front/'tsconfig.json')],env=env)
  sys.path[:0]=[str(root),str(root/'tests/unit')]
  from test_dashboard_status_preview import source,active,sample
  from api.status_preview import build_preview
  states={'stopped':sample(),'activation_required':sample(source(selected=True)),'delivery_unconfirmed':sample(active()),'receiving':sample(active(delivery='observed')),'gap':sample(active(delivery='observed',gap=True)),'capacity':sample(active(capacity=True))}
  states['all_unsupported']=build_preview([source(name,supported=False,preflight='unsupported') for name in ('audit_exec','journal_auth','proc_lifecycle')],'2026-11-14T12:00:00.000000Z')
  for name,unit_state in [('starting','activating'),('stopping','deactivating'),('unknown','unknown')]:
   row=active();row['units']['runtime']=unit_state;states[name]=sample(row)
  (front/'status_cases.json').write_text(json.dumps(states))
  shutil.copyfile(root/'tests/frontend/status_preview_fixture.tsx',front/'status-preview.tsx');shutil.copyfile(root/'tests/frontend/status_preview_fixture.html',front/'status-preview.html')
  (front/'vite.status.config.ts').write_text('import {defineConfig} from "vite";export default defineConfig({build:{outDir:"dist-status-preview",rollupOptions:{input:'+json.dumps(str(front/'status-preview.html'))+'}}});')
  run.phase('build_fixture',[str(args.node),str(args.modules/'vite/bin/vite.js'),'build',str(front),'--config',str(front/'vite.status.config.ts')],env=env)
  browser=run.path/'browser';browser.mkdir(mode=0o700)
  run.phase('browser',[str(args.browser_python),'-B',str(root/'tests/integration/status_preview_browser.py'),'--assets',str(front/'dist-status-preview'),'--output',str(browser)])
  dev.verify(root,args.expected_manifest)
 except Exception as exc:error=str(exc)
 run.finish(error);print('RESULT_DIRECTORY',run.path);return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
