"""Lab-only clock/exception-location trace; never emits request/sample content.

The authenticated guest controller temporarily selects this entry point with the
unchanged installed service identity, namespaces, grants and resource ceilings.
This instrumentation is diagnostic, not an uninstrumented acceptance pass.
"""
from collections import deque
import json,sys,time,traceback
from pathlib import Path


def main():
    assert Path('/opt/hids-ce3a-lab/timing-fixture').read_text().strip()=='d09c0455-4680-43b2-8ce3-89606ad4673c'
    sys.path.insert(0,'/opt/hids-process-pipeline/code')
    from engine.ingestion import context_backend as backend,context_receiver as receiver
    # Diagnostic-only tighter admission, never an expanded ceiling. The fixed
    # root-created marker chooses this experiment; production has no such hook.
    pacing=Path('/opt/hids-ce3a-lab/timing-rate-ceiling')
    if pacing.exists():
        assert pacing.read_text().strip()=='8'
        original_admit=receiver.Pending.admit;states={}
        def paced_admit(pending,value):
            pending.authority();receiver.c.request(value,pending.source,pending.mode)
            receiver.c.c.require(value['sample_id'] not in pending.items and value['sample_id'] not in pending.completed,'id_conflict')
            current=pending.now();tokens,updated=states.get(id(pending),(4_000_000_000,current))
            receiver.c.c.require(current>=updated)
            tokens=min(4_000_000_000,tokens+min(current-updated,1_000_000_000)*8)
            if tokens<1_000_000_000:
                states[id(pending)]=(tokens,current);pending.count('rate_rejected');return False
            states[id(pending)]=(tokens-1_000_000_000,current)
            return original_admit(pending,value)
        receiver.Pending.admit=paced_admit
    original=backend.serve;points=deque(maxlen=128);begin=time.monotonic_ns();cpu=time.thread_time_ns()
    def clock():
        current=time.monotonic_ns();frame=sys._getframe(1)
        points.append((frame.f_code.co_name,frame.f_lineno,current-begin,time.thread_time_ns()-cpu))
        return current
    def traced(*args,**kwargs):
        try:return original(*args,**kwargs,now=clock)
        except BaseException as exc:
            frames=[dict(function=f.name,line=f.lineno) for f in traceback.extract_tb(exc.__traceback__) if f.filename.endswith('context_receiver.py')]
            print(json.dumps(dict(diagnostic_only=True,error_type=type(exc).__name__,receiver_frames=frames,clock_points=list(points))),flush=True)
            raise
    backend.serve=traced
    return backend.main()


if __name__=='__main__':raise SystemExit(main())
