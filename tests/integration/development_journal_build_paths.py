"""Verified offline journal builds across folders; never opens a live journal."""
import argparse
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
import build_development_deb as build
import dev
import m3_workflow as workflow


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--expected-manifest',required=True)
    parser.add_argument('--comparison-source',type=Path,required=True)
    parser.add_argument('--comparison-manifest',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if sys.platform!='linux' or platform.machine()!='aarch64' or os.getuid()==0 or os.getuid()!=os.geteuid():
        raise RuntimeError('ordinary_linux_arm64_user_required')
    dev.verify(ROOT,args.expected_manifest)
    other=args.comparison_source.resolve()
    if other==ROOT:raise RuntimeError('distinct_source_folders_required')
    dev.verify(other,args.comparison_manifest)
    names={n for n in dev.source_files(ROOT) if n.startswith('collector/')}
    if names!={n for n in dev.source_files(other) if n.startswith('collector/')}:
        raise RuntimeError('collector_inventory_differs')
    if any((ROOT/n).read_bytes()!=(other/n).read_bytes() for n in names):
        raise RuntimeError('collector_inputs_differ')
    workflow.ROOT=ROOT
    run=workflow.Run(args.output,'development_journal_build_paths',args.expected_manifest)
    error=None
    try:
        first=run.path/'journal-reader-a'
        second_dir=run.path/'different-output-directory';second_dir.mkdir(mode=0o700)
        second=second_dir/'journal-reader-b'
        script='import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from build_development_deb import build_journal_reader;build_journal_reader(Path(sys.argv[2]),Path(sys.argv[3]))'
        for label,source,destination in [('a',ROOT,first),('b',other,second)]:
            run.phase('build_'+label,[sys.executable,'-B','-c',script,str(ROOT/'scripts'),str(source),str(destination)])
            run.phase('help_'+label,[str(destination),'--help'])
        if first.read_bytes()!=second.read_bytes():raise RuntimeError('build_folder_changes_binary')
        if any(str(source).encode() in first.read_bytes() for source in (ROOT,other)):
            raise RuntimeError('absolute_source_path_embedded')
        sources=[s for s in build.JOURNAL_SOURCES if s!='collector/src/journal/reader_main.cpp']
        for label,source,arguments in [('journal','tests/unit/m2_journal_test.cpp',['tests/fixtures/journal/ssh-event.json','tests/fixtures/journal/contract-cases.json']),('runtime','tests/unit/m2_runtime_test.cpp',['tests/fixtures/journal/ssh-event.json'])]:
            binary=run.path/(label+'-test')
            run.phase(label+'_link',['/usr/bin/c++',*build.JOURNAL_FLAGS,*sources,source,'-lsystemd','-o',str(binary)])
            run.phase(label+'_test',[str(binary),*arguments])
        dev.verify(ROOT,args.expected_manifest);dev.verify(other,args.comparison_manifest)
        compiler=Path('/usr/bin/c++').resolve()
        dev.write_new(run.path/'comparison.json',dev.json_bytes(dict(
            result='passed',source_manifest=args.expected_manifest,
            comparison_manifest=args.comparison_manifest,collector_inputs=len(names),
            binary_sha256=dev.sha(first),binary_bytes=first.stat().st_size,
            binaries_identical=True,absolute_source_paths_absent=True,
            compiler=str(compiler),compiler_sha256=dev.sha(compiler),
            compiler_version=subprocess.check_output(['/usr/bin/c++','--version'],text=True).splitlines()[0],
            scope='same pinned compiler/collector inputs; not whole-package or cross-toolchain reproducibility'
        )),private=True)
    except Exception as exc:error=str(exc)
    run.finish(error)
    print('RESULT_DIRECTORY',run.path)
    return 1 if error else 0


if __name__=='__main__':raise SystemExit(main())
