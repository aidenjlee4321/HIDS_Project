"""Ordinary-user terminal navigation to existing, fixed root CLI operations.

No credentials, source state, grants or history are stored by this menu.
"""
import os
import subprocess
import sys

ACTIONS={
 '16':('/usr/bin/hids-dashboard','open','--with-process-investigation-search','--temporary-browser-userns'),
 '13':('/usr/bin/hids-sources','start-process-context'),
 '15':('/usr/bin/hids-dashboard','open','--with-process-investigation','--temporary-browser-userns'),
 '14':('/usr/bin/hids-dashboard','open','--with-process-context','--temporary-browser-userns'),
 '12':('/usr/bin/hids-dashboard','open','--recent-process','--retained-audit','--with-status','--with-ssh-evidence','--temporary-browser-userns'),
 '1':('/usr/bin/hids-dashboard','open','--recent-process','--retained-audit','--with-status','--temporary-browser-userns'),
 '2':('/usr/bin/hids-sources','overview'),
 '3':('/usr/bin/hids-sources','start-process'),
 '4':('/usr/bin/hids-sources','stop'),
 '6':('/usr/bin/hids-sources','archive-pending'),
 '7':('/usr/bin/hids-sources','choose'),
 '10':('/usr/bin/hids-ssh-watchpoint',),
 '11':('/usr/bin/hids-dashboard','open','--recent-process','--retained-audit','--with-status','--with-search','--with-ssh','--with-ssh-findings','--temporary-browser-userns'),
 '9':('/usr/bin/hids-dashboard','open','--recent-process','--retained-audit','--with-status','--with-search','--with-ssh','--temporary-browser-userns'),
 '8':('/usr/bin/hids-dashboard','open','--recent-process','--retained-audit','--with-status','--with-search','--temporary-browser-userns'),
}
PROMPT='HIDS authorization (Linux password): '
HELP='''HIDS collects only after explicit root authorization and a START confirmation.
Process activity contains native fork/execution/exit and process/thread IDs.
Ordinary process collection omits executable paths, user identities, arguments and calendar activity time.
13 separately offers future-interval sampled executable-link bytes and numeric UIDs.
Its extra SAMPLE CONTEXT consent is never remembered; no arguments or historical actor identity is inferred.
14 opens a separately authorized context-only snapshot and starts no collection.
Existing approved Audit history may be viewed; this menu does not configure Audit.
Optional SSH collection requires selection and START in 7; it has a 100-record trial budget.
Messages can contain usernames, addresses and sensitive text; the service journal group
has broader underlying access than the exact SSH filter. The invalid-account message watchpoint is default-off and manually evaluated.
Opening loads a new bounded saved-history snapshot and one source-status sample.
Status becomes stale after 30 seconds; close the viewer and choose 1 to check again.
Opening, checking sources, closing this menu and rebooting do not start collection.
Closing the viewer/menu does not stop independently authorized collection.
Use 4 to request a scoped stop. Saved choices have a finite revision limit.
Use 8 for a new explicitly authorized frozen snapshot with bounded search.
Use 12 for a separate SSH capture-evidence sample; it starts nothing and adds no SSH messages.
Use 7 for guided source choices with a separate START or SAVE NONE confirmation.
Use 6 only to archive interrupted choice files after sources stop; no file is deleted.
'''
MENU='''
HIDS · saved activity

VIEW SAVED ACTIVITY (starts no collection)
1  Open activity and source-status snapshot
8  Open snapshot with search
9  Include saved SSH messages
11 Include saved SSH findings
12 Check SSH capture evidence (separate sample)
14 Open sampled process context (separate authorization)
15 Open process observations workspace (separate authorization)
16 Search context observations (new separate authorization)

CHECK OR STOP
2  Check sources, saved choices and requirements
4  Stop this setup's collection (separate STOP confirmation)

COLLECTION AND MAINTENANCE (separate confirmations)
7  Choose sources with guided review
3  Start process collection (separate START confirmation)
13 Start process with optional context (separate SAMPLE CONTEXT and START)
10 Prepare/evaluate the informational SSH watchpoint
6  Archive interrupted choice files (stopped sources; preserves contents)

5  Explain collected information and limits
0  Close this menu (collection unchanged)
'''

def main():
 if len(sys.argv)!=1 or os.getuid()==0 or os.getuid()!=os.geteuid() or not sys.stdin.isatty() or not sys.stdout.isatty():
  print('Open HIDS from an ordinary Linux user terminal or the HIDS application entry.',file=sys.stderr);return 1
 print('Actions use the existing sudo authorization. No password is saved by HIDS.')
 print('Opening/checking does not start collection. Closing does not stop a collector.')
 try:
  while True:
   print(MENU);choice=input('Choose 0–16: ').strip()
   if choice=='0':return 0
   if choice=='5':print(HELP);continue
   if choice not in ACTIONS:print('Choose one of the listed numbers.');continue
   try:result=subprocess.run(['/usr/bin/sudo','-p',PROMPT,'--',*ACTIONS[choice]],check=False)
   except OSError:
    print('The action could not open. Check that the HIDS package and sudo are installed.');continue
   if result.returncode:print('The action did not finish successfully. Check source status before retrying; no automatic retry was made.')
 except EOFError:return 0
 except KeyboardInterrupt:
  print('\nMenu interrupted. Collection state is not inferred; use source status to check.');return 130

if __name__=='__main__':raise SystemExit(main())
