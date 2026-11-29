"""Draft R-01 pure status projection. No files, sockets, collection or HTTP routes.

Inputs are synthetic or explicitly root-supplied metadata; this module does not
establish a production status reader or expand any existing session scope.
"""
import datetime
import math

FORMAT='hids.status-preview/1'
VALID_FOR_SECONDS=30 # Proposed maximum age, not an availability/release guarantee.
SOURCES={'audit_exec':'Audit execution','journal_auth':'Authentication logs','proc_lifecycle':'Process lifecycle'}
STATES={'inactive','active','activating','deactivating','failed','unknown'}
REASONS={'stopped','activation_required','starting','stopping','delivery_unconfirmed','receiving','attention','unknown','unsupported'}

class InvalidStatus(ValueError):pass

def require(value):
 if not value:raise InvalidStatus('status metadata unavailable')

def project_source(value):
 require(type(value) is dict and set(value)=={'id','selected','supported','preflight','units','ownership','delivery','gap','capacity'})
 require(type(value['id']) is str and value['id'] in SOURCES and type(value['selected']) is bool and type(value['supported']) is bool)
 require(type(value['preflight']) is str and value['preflight'] in ('eligible','blocked','unknown','unsupported'))
 require(type(value['units']) is dict and set(value['units'])=={'runtime','collector','backend','socket'} and all(type(v) is str and v in STATES for v in value['units'].values()))
 require(type(value['ownership']) is str and value['ownership'] in ('matched','unconfirmed') and type(value['delivery']) is str and value['delivery'] in ('observed','unconfirmed'))
 require(value['gap'] is None or type(value['gap']) is bool);require(value['capacity'] is None or type(value['capacity']) is bool)
 units=value['units'];values=list(units.values())
 if not value['supported']:
  # An unsupported catalog entry with active components still needs inspection.
  code='unsupported' if all(v=='inactive' for v in values) else 'unknown'
 elif 'unknown' in values:code='unknown'
 elif 'failed' in values:code='attention'
 elif all(v=='inactive' for v in values):code='activation_required' if value['selected'] else 'stopped'
 elif not value['selected'] or value['ownership']!='matched':code='unknown'
 elif 'deactivating' in values:code='stopping'
 elif 'activating' in values:code='starting'
 elif units['runtime']!='active' or not all(v=='active' for v in values):code='attention'
 elif value['gap'] is True or value['capacity'] is True:code='attention'
 elif value['delivery']=='observed':code='receiving'
 else:code='delivery_unconfirmed'
 # Delivery/gap/capacity signals are only applicable to a matched active interval.
 current=value['supported'] and value['selected'] and value['ownership']=='matched' and all(v=='active' for v in values)
 return dict(id=value['id'],label=SOURCES[value['id']],selected=value['selected'],preflight=value['preflight'],state=code,delivery=value['delivery'] if current else 'unconfirmed',gap=value['gap'] if current else None,capacity=value['capacity'] if current else None)

def build_preview(values,checked_at):
 require(type(values) is list and len(values)==3)
 require(type(checked_at) is str)
 try:parsed=datetime.datetime.strptime(checked_at,'%Y-%m-%dT%H:%M:%S.%fZ')
 except (ValueError,TypeError):raise InvalidStatus('status metadata unavailable') from None
 require(parsed.strftime('%Y-%m-%dT%H:%M:%S.%fZ')==checked_at)
 sources=[project_source(v) for v in values];require({v['id'] for v in sources}==set(SOURCES))
 return dict(format=FORMAT,checked_at=checked_at,valid_for_seconds=VALID_FOR_SECONDS,snapshot_only=True,sources=sorted(sources,key=lambda v:v['id']))

def presentation(snapshot,elapsed_seconds):
 # For fixtures: age is elapsed monotonic time plus verified sample age, never a
 # difference between the browser wall clock and server UTC. No transport exists.
 require(type(snapshot) is dict and snapshot.get('format')==FORMAT)
 if type(elapsed_seconds) not in (int,float) or not math.isfinite(elapsed_seconds) or elapsed_seconds<0 or elapsed_seconds>=VALID_FOR_SECONDS:return 'stale'
 states={s['state'] for s in snapshot['sources']}
 if 'attention' in states:return 'attention'
 if 'unknown' in states:return 'unknown'
 if 'receiving' in states:return 'receiving'
 if states & {'starting','stopping','delivery_unconfirmed'}:return 'unconfirmed'
 if 'activation_required' in states:return 'activation_required'
 if states=={'unsupported'}:return 'unsupported'
 return 'stopped'
