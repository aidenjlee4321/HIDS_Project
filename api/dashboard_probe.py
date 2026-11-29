"""Private fixed-origin HTTPS readiness probe; no grants, records or redirects.

The root launcher runs this in its own process group with a hard wall timeout.
Socket inactivity limits alone cannot bound a peer that trickles response headers.
"""
import http.client
from pathlib import Path
import ssl
import subprocess
import sys
import time


def ready(cert):
    deadline=time.monotonic()+20
    context=ssl.create_default_context(cafile=str(cert))
    while time.monotonic()<deadline:
        connection=None
        try:
            remaining=deadline-time.monotonic()
            if remaining<=0:return False
            result=subprocess.run(['/usr/bin/systemctl','show','hids-dashboard.service','-p','ActiveState','--value'],capture_output=True,text=True,timeout=min(3,remaining))
            if result.returncode or len(result.stdout)>32:return False
            state=result.stdout.strip()
            if state=='activating':time.sleep(min(.1,max(0,deadline-time.monotonic())));continue
            if state!='active':return False
            remaining=deadline-time.monotonic()
            if remaining<=0:return False
            connection=http.client.HTTPSConnection('127.0.0.1',18765,context=context,timeout=min(.5,remaining))
            connection.request('GET','/',headers={'Host':'127.0.0.1:18765','Connection':'close'})
            response=connection.getresponse()
            return response.status==200 and time.monotonic()<deadline
        except ssl.SSLCertVerificationError:return False
        except (OSError,subprocess.TimeoutExpired):
            time.sleep(min(.1,max(0,deadline-time.monotonic())))
        finally:
            if connection is not None:connection.close()
    return False


def main():
    try:return 0 if len(sys.argv)==2 and ready(Path(sys.argv[1])) else 1
    except Exception:return 1


if __name__=='__main__':raise SystemExit(main())
