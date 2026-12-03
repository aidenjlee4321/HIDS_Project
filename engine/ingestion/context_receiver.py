"""R-04 optional queue/commit path; never reads procfs or alters lifecycle ACKs."""
from collections import deque
import os
import select
import socket
import sqlite3
import time
from engine.ingestion import context_contract as c
from engine.ingestion.process_receiver import peer_uid
from engine.database.context_store import Store

COUNTERS=('admitted','rate_rejected','queue_rejected','committed','duplicate','failed','producer_rate_rejected','producer_queue_rejected')
SUPERVISION_NS=50_000_000


class Pending:
    def __init__(self, source, authority, *, mode='live', now=time.monotonic_ns):
        c.scope(source,mode)
        self.source=source;self.authority=authority;self.mode=mode;self.now=now
        self.items={};self.queue=deque();self.active=None;self.active_ns=None;self.completed=set()
        self.tokens=32_000_000_000;self.updated=now()
        self.counts=dict.fromkeys(COUNTERS,0)

    def count(self,key):self.counts[key]=min(2**32-1,self.counts[key]+1)

    def admit(self,value):
        self.authority();c.request(value,self.source,self.mode)
        now=self.now();c.c.require(now>=self.updated and c.decimal(value['queued_ns'])<=now)
        # Fixed-point bucket: one request costs one billion units, refill 32/ns.
        self.tokens=min(32_000_000_000,self.tokens+min(now-self.updated,1_000_000_000)*32)
        self.updated=now
        ident=value['sample_id']
        # No duplicate work/resampling, including while its immutable result awaits commit.
        if ident in self.items or ident in self.completed:raise c.c.Invalid('id_conflict')
        if self.tokens<1_000_000_000:self.count('rate_rejected');return False
        self.tokens-=1_000_000_000
        if len(self.items)>=32:self.count('queue_rejected');return False
        self.items[ident]=value;self.queue.append(ident);self.count('admitted');return True

    def take(self):
        self.authority()
        if self.active is not None or not self.queue:return None
        ident=self.queue.popleft();self.active=ident;self.active_ns=self.now()
        return self.items[ident]

    def finish(self,value,store,*,received_ns=None):
        self.authority();c.validate(value,self.source,self.mode)
        c.c.require(self.active==value['sample_id'] and self.active in self.items)
        req=self.items[self.active]
        c.c.require(c.c.dump(value['cause'])==c.c.dump(req['cause']) and value['timing']['queued_ns']==req['queued_ns'])
        current=self.now()
        c.c.require(self.active_ns<=c.decimal(value['timing']['begin_ns'])
                    <=c.decimal(value['timing']['end_ns'])
                    <=(current if received_ns is None else received_ns)<=current)
        try:result,_=store.put(value)
        except (OSError,sqlite3.Error):
            if store.committed(value) is None:raise
            result='duplicate'
        self.authority()
        # Pending release only follows confirmed COMMIT, never slot admission.
        c.c.require(len(self.completed)<10000,'capacity_exceeded');self.completed.add(self.active)
        del self.items[self.active];self.active=None;self.active_ns=None;self.count('committed' if result=='stored' else 'duplicate')
        return c.acknowledgement(value['sample_id'],result)


def serve(producer_listener,reader_listener,path,source,expected_uid,authority,*,mode='live',
          stopped=lambda:False,ready=lambda:None,diagnostics=lambda _:None,now=time.monotonic_ns,store_options=None):
    if os.getuid()==0:raise PermissionError('backend_must_be_unprivileged')
    c.c.integer(expected_uid,1,2**31-1)
    listeners=(producer_listener,reader_listener)
    for listener in listeners:
        c.c.require(listener.family==socket.AF_UNIX and listener.getsockopt(socket.SOL_SOCKET,socket.SO_TYPE)==socket.SOCK_STREAM
                    and listener.getsockopt(socket.SOL_SOCKET,socket.SO_ACCEPTCONN))
        listener.setblocking(False)
    authority();pending=Pending(source,authority,mode=mode,now=now)
    store=None
    peers=[None,None];framers=[c.c.Framer(c.REQUEST_LIMIT),c.c.Framer(c.RESULT_LIMIT)]
    outgoing=b'';active_since=None;last_report=0;failed=False
    def report(state,reason='not_assessed'):
        diagnostics(dict(version=1,source=source,state=state,volatile=True,history_may_be_incomplete=True,
                         counts=dict(pending.counts),pending=len(pending.items),reason=reason))
    def flush():
        nonlocal outgoing
        if not outgoing:return
        try:
            sent=peers[1].send(outgoing,socket.MSG_NOSIGNAL)
            if sent==0:raise EOFError()
            outgoing=outgoing[sent:]
        except (BlockingIOError,InterruptedError):pass
    try:
        store=Store(path,source,mode=mode,authorize=authority,**(store_options or {}))
        report('ready');ready()
        while not stopped():
            authority();current=now()
            if active_since is not None and current-active_since>SUPERVISION_NS:
                raise TimeoutError('sampling_supervision_target_exceeded')
            # Do not spend a timed reader's allowance on a diagnostics fsync,
            # producer admission or avoidable polling. Grants still reopen at
            # every admission/read/commit boundary; nothing caches authority.
            if active_since is None and current-last_report>=1_000_000_000:report('running');last_report=current
            if outgoing:flush()
            if peers[1] is not None and not outgoing and active_since is None and pending.queue:
                request=pending.take()
                if request is not None:
                    outgoing=c.c.dump(request).encode('ascii')+b'\n';active_since=now();flush()
            reads=[listener for i,listener in enumerate(listeners) if peers[i] is None]
            reads.extend(peer for i,peer in enumerate(peers) if peer is not None
                         and (i==1 or active_since is None and not outgoing))
            writes=[peers[1]] if outgoing and peers[1] is not None else []
            wait=.05 if active_since is None else max(0.,(SUPERVISION_NS-(now()-active_since))/1_000_000_000)
            readable,writable,_=select.select(reads,writes,[],wait)
            if active_since is not None and now()-active_since>SUPERVISION_NS:
                # Distinguish a grant revoked during the wait from a live
                # but unresponsive reader. Neither path may publish a result.
                authority()
                raise TimeoutError('sampling_supervision_target_exceeded')
            for listener in listeners:
                if listener not in readable:continue
                connection,_=listener.accept();connection.setblocking(False)
                index=listeners.index(listener)
                if peer_uid(connection)!=expected_uid:connection.close();continue
                authority();peers[index]=connection
            if writable and outgoing:flush()
            for index in (1,0):
                peer=peers[index]
                if index==0 and (active_since is not None or outgoing):continue
                if peer is None or peer not in readable:continue
                try:data=peer.recv(4096)
                except (BlockingIOError,InterruptedError):continue
                if not data:raise EOFError('context_peer_closed')
                for raw in framers[index].feed(data):
                    # feed yields only complete frames. Enforce the reader's
                    # response target here, before backend validation. This
                    # catches a stall after select but before recv/framing.
                    received_ns=now() if index==1 else None
                    if received_ns is not None and active_since is not None and received_ns-active_since>SUPERVISION_NS:
                        authority()
                        raise TimeoutError('sampling_supervision_target_exceeded')
                    authority();value=c.decode(raw,request_frame=index==0)
                    if index==0:
                        if value.get('message_type')=='producer_status':
                            c.c.keys(value,'protocol_version message_type source rate_rejected queue_rejected')
                            c.c.require(type(value['protocol_version']) is int and value['protocol_version']==1 and value['source']==source)
                            for key in ('rate_rejected','queue_rejected'):
                                c.c.integer(value[key],pending.counts['producer_'+key],2**32-1)
                                pending.counts['producer_'+key]=value[key]
                        else:
                            c.request(value,source,mode)
                            c.c.require(not store.known(value['sample_id']),'id_conflict')
                            pending.admit(value)
                    else:
                        c.c.require(active_since is not None and not outgoing)
                        ack=pending.finish(value,store,received_ns=received_ns)
                        outgoing=c.c.dump(ack).encode('ascii')+b'\n';active_since=None
    except BaseException as exc:
        failed=True
        pending.count('failed')
        reason=('capacity_exceeded' if isinstance(exc,c.c.Invalid) and exc.code=='capacity_exceeded' else
                'supervision_target_exceeded' if isinstance(exc,TimeoutError) else
                'authority_refused' if isinstance(exc,PermissionError) else
                'storage_failed' if isinstance(exc,(OSError,sqlite3.Error)) else 'input_or_authority_refused')
        try:report('failed',reason)
        except Exception:pass
        raise
    finally:
        if not failed:
            try:report('stopped')
            except Exception:pass
        for peer in peers:
            if peer is not None:peer.close()
        for listener in listeners:listener.close()
        if store is not None:store.close()
