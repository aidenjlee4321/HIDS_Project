"""Closed dashboard scope over independently loaded, immutable process/M4 views."""
import re
from fastapi import Request
from starlette.responses import JSONResponse
from api.pilot_app import Boundary, make_app as pilot_app
from api.pilot_sessions import Sessions, Denied
from api.history_view import ViewError

LISTS=('/v0/process/events','/v0/history/events','/v0/history/findings')


def make_app(authority,assets,process,history,sessions=None,*,status_sample=None,ssh=None,ssh_findings=None,evidence_sample=None,context=None,investigation=None):
    # Count conservative family representations plus combined object framing.
    if process is not None and history is not None and process.serialized_bytes+history.serialized_bytes+64>8*1024*1024:
        process=None
    if ssh is not None and sum(v.serialized_bytes for v in (process,history,ssh) if v is not None)+128>8*1024*1024:ssh=None
    if ssh is None or ssh_findings is not None and sum(v.serialized_bytes for v in (process,history,ssh,ssh_findings) if v is not None)+256>8*1024*1024:ssh_findings=None
    state=sessions if sessions is not None else Sessions(scope='dashboard:read')
    if state.scope not in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:inspect-search','dashboard:ssh','dashboard:ssh-findings','dashboard:ssh-evidence','process-context:read','process-investigation:read','process-investigation:search'):raise ValueError('dashboard scope required')
    if state.scope=='process-context:read' and any(v is not None for v in (process,history,status_sample,ssh,ssh_findings,evidence_sample)):raise ValueError('context-only session required')
    if state.scope!='process-context:read' and context is not None:raise ValueError('fresh context authorization required')
    if state.scope in ('process-investigation:read','process-investigation:search') and any(v is not None for v in (process,history,status_sample,ssh,ssh_findings,evidence_sample,context)):raise ValueError('investigation-only session required')
    if state.scope not in ('process-investigation:read','process-investigation:search') and investigation is not None:raise ValueError('fresh investigation authorization required')
    wrapped,state=pilot_app(authority,assets,state,scheme='https',shell='dashboard.html')
    app=wrapped.app
    app.router.routes[:]=[r for r in app.router.routes if getattr(r,'path',None)!='/v0/pilot']
    def authorize(request,scope=None):
        if state.scope in ('process-investigation:read','process-investigation:search') and request.url.path!='/v0/dashboard' and not request.url.path.startswith('/v0/process-investigation'):raise Denied()
        if state.scope=='process-context:read' and request.url.path!='/v0/dashboard' and not request.url.path.startswith('/v0/process-context'):raise Denied()
        token=request.headers.get('authorization','')
        if not token.startswith('Bearer ') or token.count(' ')!=1:raise Denied()
        token=token[7:];state.authorize(token,scope or state.scope);return token
    def response(value,detail=False):
        result=JSONResponse(value)
        if len(result.body)>(32768 if detail else 65536):raise ViewError()
        return result
    @app.exception_handler(ViewError)
    async def unavailable(request,exc):return JSONResponse({'error':'history unavailable'},status_code=404)
    @app.get('/v0/source-status')
    async def source_status(request:Request):
        if state.scope not in ('dashboard:inspect','dashboard:inspect-search','dashboard:ssh','dashboard:ssh-findings','dashboard:ssh-evidence'):raise Denied()
        authorize(request)
        if status_sample is None:raise ViewError()
        try:value=status_sample.response()
        except Exception:raise ViewError() from None
        result=JSONResponse(value)
        if len(result.body)>16384:raise ViewError()
        return result
    @app.get('/v0/ssh-capture-evidence')
    async def capture_evidence(request:Request):
        if state.scope!='dashboard:ssh-evidence':raise Denied()
        authorize(request)
        if evidence_sample is None:raise ViewError()
        try:value=evidence_sample.response()
        except Exception:raise ViewError() from None
        result=JSONResponse(value)
        if len(result.body)>4096:raise ViewError()
        return result
    @app.get('/v0/dashboard')
    async def summary(request:Request):
        authorize(request)
        if state.scope in ('process-investigation:read','process-investigation:search'):
            return response(dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',investigation=dict(available=investigation is not None,snapshot=investigation.summary() if investigation is not None else None)))
        if state.scope=='process-context:read':
            return response(dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',context=dict(available=context is not None,snapshot=context.summary() if context is not None else None)))
        value=dict(format='hids.dashboard-view/1',history_only=True,monitoring_status='not_assessed',process=dict(available=process is not None,snapshot=process.summary() if process is not None else None),history=dict(available=history is not None,snapshot=history.summary() if history is not None else None))
        if state.scope in ('dashboard:ssh','dashboard:ssh-findings'):value['ssh']=dict(available=ssh is not None,snapshot=ssh.summary() if ssh is not None else None)
        if state.scope=='dashboard:ssh-findings':value['ssh_findings']=dict(available=ssh_findings is not None,snapshot=ssh_findings.summary() if ssh_findings is not None else None)
        return response(value)
    @app.get('/v0/history')
    async def history_summary(request:Request):
        authorize(request)
        if history is None:raise ViewError()
        return response(history.summary())
    async def listing(request,view,kind):
        token=authorize(request)
        if view is None:raise ViewError()
        query=request.scope.get('query_string',b'');cursor=None
        if query:
            if not re.fullmatch(rb'cursor=[A-Za-z0-9_-]{1,512}',query):raise ViewError()
            cursor=query[7:].decode('ascii')
        return response(view.page(kind,token,cursor))
    async def detail(request,view,kind,key):
        authorize(request)
        if view is None:raise ViewError()
        return response(view.detail(kind,key),True)
    def context_authorize(request):
        if state.scope!='process-context:read':raise Denied()
        authorize(request,'process-context:read')
    @app.get('/v0/process-context')
    async def context_summary(request:Request):
        context_authorize(request)
        if context is None:raise ViewError()
        return response(context.summary())
    @app.get('/v0/process-context/samples')
    async def context_samples(request:Request):
        context_authorize(request);return await listing(request,context,'process-context')
    @app.get('/v0/process-context/samples/{key}')
    async def context_detail(request:Request,key:str):
        context_authorize(request);return await detail(request,context,'process-context',key)
    from api.investigation_view import PREFIX as INVESTIGATION
    def investigation_authorize(request):
        if state.scope not in ('process-investigation:read','process-investigation:search'):raise Denied()
        token=authorize(request,state.scope)
        if investigation is None:raise ViewError()
        return token
    def cursor(request,required=False):
        query=request.scope.get('query_string',b'')
        if not query and not required:return None
        if not re.fullmatch(rb'cursor=[A-Za-z0-9_-]{1,512}',query):raise ViewError()
        return query[7:].decode('ascii')
    from api.investigation_search import PATH as SAMPLE_SEARCH, SCOPE as SEARCH_SCOPE, page as sample_search
    @app.get(SAMPLE_SEARCH)
    async def investigation_search(request:Request):
        if state.scope != SEARCH_SCOPE:raise Denied()
        token=investigation_authorize(request)
        return response(sample_search(investigation,token,request.scope.get('query_string',b'')))
    @app.get(INVESTIGATION)
    async def investigation_summary(request:Request):
        investigation_authorize(request);return response(investigation.summary())
    @app.get(INVESTIGATION+'/page')
    async def investigation_continue(request:Request):
        token=investigation_authorize(request);return response(investigation.continuation(token,cursor(request,True)))
    @app.get(INVESTIGATION+'/events/{key}/samples')
    async def investigation_event_samples(request:Request,key:str):
        token=investigation_authorize(request);return response(investigation.page('event-samples',token,key=key))
    @app.get(INVESTIGATION+'/groups/{key}/events')
    async def investigation_group_events(request:Request,key:str):
        token=investigation_authorize(request);return response(investigation.page('group-events',token,key=investigation.group_number(key,token)))
    @app.get(INVESTIGATION+'/{kind}/{key}')
    async def investigation_detail(request:Request,kind:str,key:str):
        token=investigation_authorize(request);return response(investigation.detail(kind,key,token),True)
    @app.get(INVESTIGATION+'/{kind}')
    async def investigation_list(request:Request,kind:str):
        token=investigation_authorize(request)
        if kind not in ('events','samples','groups','relationships','unlinked'):raise ViewError()
        return response(investigation.page(kind,token,cursor(request)))
    @app.get('/v0/process/events')
    async def process_events(request:Request):return await listing(request,process,'process')
    @app.get('/v0/process/events/{key}')
    async def process_detail(request:Request,key:str):return await detail(request,process,'process',key)
    @app.get('/v0/history/events')
    async def events(request:Request):return await listing(request,history,'events')
    @app.get('/v0/history/findings')
    async def findings(request:Request):return await listing(request,history,'findings')
    @app.get('/v0/history/events/{key}')
    async def event(request:Request,key:str):return await detail(request,history,'events',key)
    @app.get('/v0/history/findings/{key}')
    async def finding(request:Request,key:str):return await detail(request,history,'findings',key)
    def ssh_authorize(request):
        if state.scope not in ('dashboard:ssh','dashboard:ssh-findings'):raise Denied()
        authorize(request)
    @app.get('/v0/ssh')
    async def ssh_summary(request:Request):
        ssh_authorize(request)
        if ssh is None:raise ViewError()
        return response(ssh.summary())
    @app.get('/v0/ssh/events')
    async def ssh_events(request:Request):
        ssh_authorize(request);return await listing(request,ssh,'ssh')
    @app.get('/v0/ssh/events/{key}')
    async def ssh_detail(request:Request,key:str):
        ssh_authorize(request);return await detail(request,ssh,'ssh',key)
    def finding_authorize(request):
        if state.scope!='dashboard:ssh-findings':raise Denied()
        authorize(request)
    @app.get('/v0/ssh/findings')
    async def ssh_finding_list(request:Request):
        finding_authorize(request);return await listing(request,ssh_findings,'ssh-findings')
    @app.get('/v0/ssh/findings/{key}')
    async def ssh_finding_detail(request:Request,key:str):
        finding_authorize(request);return await detail(request,ssh_findings,'ssh-findings',key)
    from api.snapshot_search import PATHS,SCOPES,InvalidSearch,page as search_page
    @app.exception_handler(InvalidSearch)
    async def invalid_search(request,exc):return JSONResponse({'error':'invalid search'},status_code=400)
    async def search(request,family):
        if state.scope not in SCOPES:raise Denied()
        token=authorize(request)
        view=process if family=='process' else history
        if view is None:raise ViewError()
        return response(search_page(view,family,token,request.scope.get('query_string',b'')))
    @app.get(PATHS['process'])
    async def search_process(request:Request):return await search(request,'process')
    @app.get(PATHS['events'])
    async def search_events(request:Request):return await search(request,'events')
    @app.get(PATHS['findings'])
    async def search_findings(request:Request):return await search(request,'findings')
    enabled=(tuple(PATHS.values()) if state.scope in SCOPES else ()) + ((SAMPLE_SEARCH,) if state.scope == SEARCH_SCOPE else ())
    return Boundary(app,authority,'https',LISTS+tuple(INVESTIGATION+'/'+k for k in ('events','samples','groups','relationships','unlinked','page') if state.scope in ('process-investigation:read','process-investigation:search'))+enabled+(('/v0/ssh/events',) if state.scope in ('dashboard:ssh','dashboard:ssh-findings') else ())+(('/v0/ssh/findings',) if state.scope=='dashboard:ssh-findings' else ())+(('/v0/process-context/samples',) if state.scope=='process-context:read' else ()),{path:1024 for path in enabled}),state
