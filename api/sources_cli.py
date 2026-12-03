"""Root terminal source choice/confirmation; uses the approved setup manager."""
import json
import os
import sys
from api.setup_contract import require,MAX_REVISIONS

def start_block(current,view,owned):
    # Explain existing refusal conditions before consent; do not migrate, prune,
    # initialize or repair anything. The manager independently checks again.
    from api.setup_manager import HELD
    if current['revision']>=MAX_REVISIONS:return 'Saved source-choice history is full ('+str(MAX_REVISIONS)+' revisions). Start is unavailable; existing revisions are retained.'
    if any(entry['state'] in (*HELD,'initialization_failed') for entry in owned['instances'].values()):return 'An owned interval is active, failed or unconfirmed. Check status and request a confirmed stop before starting again.'
    audit=next(s for s in view['sources'] if s['id']=='audit_exec')
    if audit['checks'].get('hids_collection')!='inactive':return 'Managed components are not confirmed inactive. Check status before starting; no unknown instance will be taken over.'
    process=next(s for s in view['sources'] if s['id']=='proc_lifecycle')
    if process['preflight']!='eligible':return 'Process start requirements are not satisfied. Check source status; no source was started.'
    return None

def overview(current,view,owned):
    print('Source check: metadata only; no event sampling or activation.')
    print('Saved choices: '+(', '.join(s['label'] for s in view['sources'] if s['id'] in current['selected']) or 'None'))
    print('Source-choice history: '+str(current['revision'])+' of '+str(MAX_REVISIONS)+' revisions used. Earlier choices are retained.')
    labels={'eligible':'Eligible to attempt activation','blocked':'Start requirements not satisfied','unknown':'Requirements not established','unsupported':'Not supported in this build'}
    for source in view['sources']:
        print('\n'+source['label']+': '+labels[source['preflight']])
        print(source['limitation'])
        if source['id']=='proc_lifecycle':
            print('Managed process components: '+('all inactive' if source['checks'].get('hids_collection')=='inactive' else 'not confirmed inactive'))
        elif source['id']=='journal_auth':
            runtime=ssh_runtime(owned)
            if runtime.get('available'):
                print('Last owned SSH outcome: '+runtime['last_published_state']+'. Current delivery is not assessed.')
                if runtime.get('reason') in ('record_capacity','storage_capacity','lifecycle_capacity'):print('SSH trial capacity reached. Existing records are retained; confirm Stop before changing choices. No history is automatically deleted.')
        elif source['id']=='audit_exec':print('The separate Audit reader is not assessed by this check.')
    blocked=start_block(current,view,owned)
    if blocked:print('\nProcess start unavailable: '+blocked)
    print('\nEligibility, saved choice and delivery are separate. Current event delivery is not confirmed.')
    print('Start requires an explicit START confirmation. Stop requires STOP and applies only to owned instances.')
    print('Closing the viewer/menu does not stop independently authorized collection.')


SOURCE_ORDER=('proc_lifecycle','audit_exec','journal_auth')

def source_choices(text,eligible):
    # Fixed displayed numbers only. No provider IDs, commands or paths as input.
    import re
    if text=='none':return []
    require(type(text) is str and re.fullmatch('[123](,[123]){0,2}',text))
    numbers=text.split(',');require(len(set(numbers))==len(numbers))
    values=sorted(SOURCE_ORDER[int(n)-1] for n in numbers)
    require(set(values)<=set(eligible));return values


def choice_block(current,view,owned):
    from api.setup_manager import HELD
    if current['revision']>=MAX_REVISIONS:return 'Saved source-choice history is full. Existing choices are retained; scoped Stop remains available.'
    if any(entry['state'] in (*HELD,'initialization_failed') for entry in owned['instances'].values()):return 'An owned interval is active, failed or unconfirmed. Request a confirmed stop before changing choices.'
    audit=next(s for s in view['sources'] if s['id']=='audit_exec')
    if audit['checks'].get('hids_collection')!='inactive':return 'Managed components are not confirmed inactive. Check status before changing choices.'
    return None


def choose_sources():
    from api.setup_store import root_store
    from api.setup_preflight import assess
    from api.setup_manager import root_lock,manager,Ownership
    with root_lock():
        store=root_store();current=store.load();view=assess(current)
        blocked=choice_block(current,view,Ownership().load())
        if blocked:print(blocked);return 1
        try:store.require_capacity()
        except Exception:
            print('Source-choice storage cannot accept a new revision. Existing files are retained; use source status and stopped recovery before retrying.');return 1
    # Do not hold the source-operation lock while a human reads or chooses.
    # manager.confirm independently rechecks saved revision/fingerprint/ownership.
    sources={s['id']:s for s in view['sources']}
    print('Choose sources: requirements snapshot only; current delivery is not assessed.')
    print('Saved choices: '+(', '.join(sources[k]['label'] for k in current['selected']) or 'None'))
    print('Local choices do not save or start anything until the separate confirmation.')
    eligible={s['id'] for s in view['sources'] if s['preflight']=='eligible'}
    for number,name in enumerate(SOURCE_ORDER,1):
        source=sources[name]
        print('\n'+str(number)+'  '+source['label']+' — '+('eligible to attempt initialization' if name in eligible else 'unavailable: '+source['preflight']))
        print(source['limitation'])
    print('\nEnter eligible source numbers separated by commas, or none. No source is preselected.')
    text=input('Local choices (blank or cancel to return): ').strip()
    if text in ('','cancel'):print('Cancelled. Choices and collection unchanged.');return 0
    try:values=source_choices(text,eligible)
    except Exception:print('Choose only listed eligible numbers once, or none. Nothing was saved or started.');return 1
    print('Review local choices: '+(', '.join(sources[k]['label'] for k in values) or 'None'))
    removed=set(current['selected'])-set(values)
    if removed:print('Will remove from saved choices: '+', '.join(sources[k]['label'] for k in sorted(removed)))
    print('Saved choices never resume collection after restart. No Ubuntu logging settings change.')
    print('Closing the menu does not stop independently authorized collection. Use scoped Stop when needed.')
    confirm='START' if values else 'SAVE NONE'
    prompt='Save these choices and attempt initialization? Type START: ' if values else 'Save empty choices without initializing any source? Type SAVE NONE: '
    if input(prompt)!=confirm:print('Cancelled. Choices and collection unchanged.');return 0
    draft=dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=current,selected=values)
    with root_lock():result=manager().confirm(draft)
    print('Saved choices confirmed at revision '+str(result['confirmed']['revision'])+'.')
    meanings={'initialized_delivery_unproven':'Initialization reported; event delivery unconfirmed','initialization_failed':'Initialization failed; check source status','initialization_unconfirmed':'Initialization outcome unconfirmed; check source status'}
    for name,state in result['states'].items():print(sources[name]['label']+': '+meanings.get(state,'Outcome unconfirmed; check source status'))
    if not values:print('No source initialized. Empty saved choices do not delete retained history.')
    return int(any(state!='initialized_delivery_unproven' for state in result['states'].values()))


def process_runtime(owned):
    result=dict(available=False)
    entry=owned['instances'].get('proc_lifecycle')
    if entry is None:return result
    try:
        from engine.ingestion import process_control as p
        value=p.c.decode(p.trusted(p.STATUS,4096,0o600))
        base={'version','source','activation','generation','state','backend_exit','collector_exit'}
        witness={'runtime_pid','runtime_invocation'}
        require(type(value['version']) is int and value['version'] in (1,2,3,4))
        fields=base if value['version']==1 else base|witness
        if value['version'] in (3,4):
            import re
            fields=fields|{'part_invocations'};parts=value['part_invocations']
            require(type(parts) is dict and set(parts)<=set(p.PARTS) and all(type(v) is str and re.fullmatch('[0-9a-f]{32}',v) for v in parts.values()))
        if value['version']==4:
            fields=fields|{'context_activation'};require(p.c.uuid_valid(value['context_activation']))
        require(set(value) in (fields,fields|{'forced'}) and all(value[k]==entry[k] for k in ('source','activation','generation')))
        if value['version'] in (2,3,4):
            import re
            require(type(value['runtime_pid']) is int and value['runtime_pid']>0 and (value['runtime_invocation'] is None or type(value['runtime_invocation']) is str and re.fullmatch('[0-9a-f]{32}',value['runtime_invocation'])))
        require(value['state'] in ('starting','initialized_delivery_unproven','stopped','failed'))
        require('forced' not in value or type(value['forced']) is bool)
        for key in ('backend_exit','collector_exit'):require(value[key] is None or type(value[key]) is int and 0<=value[key]<=255)
        return dict(available=True,last_published_state=value['state'],backend_exit=value['backend_exit'],collector_exit=value['collector_exit'],forced_stop=value.get('forced'),current_monitoring='not_assessed')
    except Exception:return result


def ssh_runtime(owned):
    entry=owned['instances'].get('journal_auth')
    if entry is None:return dict(available=False)
    try:
        from engine.ingestion import ssh_control as ssh
        value=ssh.c.decode(ssh.trusted(ssh.STATUS,4096,0o600))
        require(value.get('version')==2 and all(value[k]==entry[k] for k in ('source','activation','generation')))
        require(value['state'] in ('starting','initialized_delivery_unproven','stopped','failed'))
        require(value.get('reason') in (None,'record_capacity','storage_capacity','lifecycle_capacity','source_failure'))
        return dict(available=True,last_published_state=value['state'],reason=value.get('reason'),current_monitoring='not_assessed')
    except Exception:return dict(available=False)

def start_process(*,with_context=False):
    from api.setup_store import root_store
    from api.setup_preflight import assess
    from api.setup_manager import root_lock,manager,Ownership
    with root_lock():
        store=root_store();current=store.load();view=assess(current)
        blocked=start_block(current,view,Ownership().load())
        if blocked:print(blocked);return 1
        try:store.require_capacity()
        except Exception:
            print('Source-choice storage cannot accept another revision or interrupted write. Start is unavailable; existing files are retained. Use archive-pending after a confirmed stop to archive interrupted files without deleting them.');return 1
    print('Retain native process fork/exec/exit metadata in the private bounded store.')
    if with_context:
        print('Optional future-interval sampling retains executable-link bytes and numeric real/effective UIDs in a separate private bounded store.')
        print('Paths may expose usernames or project names. Samples never prove the actor at the earlier event. No arguments, scan, detector or historical backfill.')
        require(input('Enable sampled process context for this new interval only? Type SAMPLE CONTEXT: ')=='SAMPLE CONTEXT')
    else:print('No executable/user enrichment or process detection rule. Activity wall time is unavailable.')
    print('Saved choices never resume collection after restart. No Ubuntu logging settings change.')
    require(input('Save process-only selection and initialize it now? Type START: ')=='START')
    draft=dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=current,selected=['proc_lifecycle'])
    with root_lock():print(json.dumps(manager(with_context=True).confirm(draft) if with_context else manager().confirm(draft)))
    return 0


def main():
    try:
        require(os.getuid()==os.geteuid()==0 and len(sys.argv)==2 and sys.stdin.isatty() and sys.stdout.isatty())
        op=sys.argv[1];require(op in ('status','overview','start-process','start-process-context','stop','archive-pending','choose'))
        if op=='start-process-context':return start_process(with_context=True)
        if op=='choose':return choose_sources()
        if op=='start-process':return start_process()
        if op=='archive-pending':
            from api.setup_recovery import main as recover
            return recover()
        from api.setup_manager import root_lock,manager,Ownership
        if op=='stop':
            require(input("Stop only this setup's owned HIDS instances? Type STOP: ")=='STOP')
            with root_lock():print(json.dumps(manager().stop()))
            return 0
        from api.setup_store import root_store
        from api.setup_preflight import assess
        with root_lock():
            store=root_store();current=store.load()
            if op=='overview':
                overview(current,assess(current),Ownership().load());return 0
            view=assess(current);owned=Ownership().load()
            from engine.ingestion import context_control
            print(json.dumps(dict(saved_selection=current,owned_intervals=owned,process_runtime=process_runtime(owned),sampled_context_control=context_control.status(),sources=[dict(id=s['id'],preflight=s['preflight'],checks=s['checks']) for s in view['sources']]),indent=2));return 0
    except Exception:
        print('HIDS source request refused or outcome unconfirmed. Inspect status; no automatic retry.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
