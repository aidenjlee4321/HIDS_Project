"""Optional observations around unchanged managed SSH transactions; no new rows."""
from engine.database.ssh_store import ManagedStore

class EvidenceStore(ManagedStore):
    def __init__(self,*args,evidence=None,**kwargs):
        self.evidence=evidence;self._capacity_context=None
        super().__init__(*args,**kwargs)
    def _observe(self,*args):
        if self.evidence:
            try:self.evidence.observe(*args)
            except Exception:
                try:self.evidence.invalidate()
                except Exception:pass
                self.evidence=None
    def capacity(self,reason):
        if self._capacity_context is not None:self._capacity_context.append(reason)
        return super().capacity(reason)
    def _operation(self,kind,source,activation,operation):
        prior=self._capacity_context;reasons=[];self._capacity_context=reasons
        try:
            result=operation();self._observe(kind,source,activation,result);return result
        except Exception:
            if reasons and reasons[-1] in ('record_capacity','storage_capacity','lifecycle_capacity'):self._observe('capacity',source,activation)
            raise
        finally:self._capacity_context=prior
    def activate(self,source,activation,**kwargs):return self._operation('activate',source,activation,lambda:super(EvidenceStore,self).activate(source,activation,**kwargs))
    def revoke(self,source,activation):return self._operation('revoke',source,activation,lambda:super(EvidenceStore,self).revoke(source,activation))
    def put(self,event,received_at):return self._operation('put',event.get('source_id'),event.get('activation_id'),lambda:super(EvidenceStore,self).put(event,received_at))
    def gap(self,source,activation,code):return self._operation('gap',source,activation,lambda:super(EvidenceStore,self).gap(source,activation,code))
    def note_interruption(self,source,activation,code):return self._operation('note_interruption',source,activation,lambda:super(EvidenceStore,self).note_interruption(source,activation,code))
