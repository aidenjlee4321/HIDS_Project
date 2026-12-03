export const investigationPrefix='/v0/process-investigation';
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const opaque=/^[A-Za-z0-9_-]{1,512}$/;
const number=(v:any)=>Number.isInteger(v)&&v>0&&v<=2147483647;
export function investigationPage(v:any,kind:string,view?:string){
 if(v?.format!=='hids.process.investigation-view/1'||typeof v.view_id!=='string'||!/^[0-9a-f]{32}$/.test(v.view_id)||view&&v.view_id!==view||v.kind!==kind||!Array.isArray(v.items)||v.items.length>20||v.next_cursor!==null&&!opaque.test(v.next_cursor))throw new Error('invalid page');
 const seen=new Set();
 for(const item of v.items){
  let id;
  if(['events','group-events'].includes(kind)){
   id=item.event_id;if(!uuid.test(id)||!number(item.pid)||!number(item.tid)||!['fork','exec','exit'].includes(item.action)||item.activity_wall_time!==null||!opaque.test(item.group_handle)||!Number.isInteger(item.sample_count)||item.sample_count<0||item.sample_count>128)throw new Error('invalid event');
  }else if(['samples','event-samples','unlinked'].includes(kind)){
   id=item.sample_id;if(!['sampled','unavailable','changed','budget','skipped_age'].includes(item.outcome)||!uuid.test(id)||!uuid.test(item.request_event_id)||item.linked_event_id!==null&&!uuid.test(item.linked_event_id)||item.historical_event_association!=='unverified'||typeof item.executable_preview?.truncated!=='boolean'||!(item.executable_preview.text===null||typeof item.executable_preview.text==='string'&&/^[ -~]{0,160}$/.test(item.executable_preview.text)))throw new Error('invalid sample');
  }else if(kind==='groups'){
   id=item.handle;if(!uuid.test(item.source?.activation_id)||!uuid.test(item.producer_instance_id)||!opaque.test(id)||!number(item.pid)||item.identity_claim!=='number_only_may_be_reused'||!Number.isInteger(item.event_count)||item.event_count<1||item.event_count>128)throw new Error('invalid group');
  }else if(kind==='relationships'){
   id=item.event_id;if(!['fork','exit'].includes(item.action)||!uuid.test(id)||!number(item.pid)||!number(item.tid)||!number(item.reported_parent?.tgid)||!Number.isInteger(item.reported_parent?.tid)||item.reported_parent.tid<0||item.reported_parent.tid>2147483647||item.relationship_claim!=='reported_numbers_only'||item.parent_number_group!==null&&!opaque.test(item.parent_number_group))throw new Error('invalid relationship');
  }else throw new Error('invalid kind');
  if(seen.has(id))throw new Error('duplicate row');seen.add(id);
 }
 return v;
}
export function investigationDetail(v:any,kind:string,key:string){
 if(v?.available===false)return v;
 if(kind==='events'){
  investigationPage({format:'hids.process.investigation-view/1',view_id:'0'.repeat(32),kind:'events',items:[v],next_cursor:null},'events');
  if(typeof v.envelope?.native?.timestamp_ns!=='string'||!/^\d{1,20}$/.test(v.envelope.native.timestamp_ns)||v.envelope.native.tgid!==v.pid||v.envelope.native.tid!==v.tid||v.event_id!==key||v.envelope?.event_id!==key||v.sample_list_path!==investigationPrefix+'/events/'+key+'/samples'||v.parent_number_group!==null&&!opaque.test(v.parent_number_group))throw new Error('invalid dossier');
 }else if(kind==='samples'){
  if(v.sample_id!==key||v.envelope?.sample_id!==key||v.envelope?.historical_event_association!=='unverified'||v.linked_event_id!==null&&!uuid.test(v.linked_event_id)||v.executable_display?.encoding!=='escaped_bytes'||!(v.executable_display.text===null||typeof v.executable_display.text==='string'&&/^[ -~]{0,16380}$/.test(v.executable_display.text)))throw new Error('invalid observation');
  const e=v.envelope;
  if(!uuid.test(e.cause?.event_id)||typeof e.timing?.begin_at!=='string'||e.timing.begin_at.length>64||typeof e.timing?.end_at!=='string'||e.timing.end_at.length>64)throw new Error('invalid sample times');
  for(const key of ['real_uid','effective_uid'])if(e.fields?.[key]?.state==='observed'&&(!Number.isInteger(e.fields[key].value)||e.fields[key].value<0||e.fields[key].value>4294967295))throw new Error('invalid uid');
  for(const key of ['before_ticks','after_ticks'])if(e.witness?.[key]!==null&&(typeof e.witness?.[key]!=='string'||!/^\d{1,20}$/.test(e.witness[key])))throw new Error('invalid witness');
  if(e.witness?.ticks_per_second!==null&&(!Number.isInteger(e.witness?.ticks_per_second)||e.witness.ticks_per_second<1||e.witness.ticks_per_second>1000000))throw new Error('invalid frequency');
 }else if(kind==='groups'){
  investigationPage({format:'hids.process.investigation-view/1',view_id:'0'.repeat(32),kind:'groups',items:[v],next_cursor:null},'groups');if(v.handle!==key)throw new Error('invalid number group');
 }else throw new Error('invalid detail kind');
 return v;
}
export function investigationSummary(v:any){
 if(v?.format!=='hids.process.investigation-view/1'||typeof v.view_id!=='string'||!/^[0-9a-f]{32}$/.test(v.view_id)||v.stores_frozen_separately!==true||v.historical_event_association!=='unverified'||v.monitoring_status!=='not_assessed'||v.control_status!=='unknown'||v.history_may_be_incomplete!==true)throw new Error('invalid summary');
 for(const key of ['events','samples','groups','relationships','unlinked'])if(!Number.isInteger(v.counts?.[key])||v.counts[key]<0||v.counts[key]>128)throw new Error('invalid counts');
 for(const key of ['process','context']){
  const f=v.families?.[key];if(typeof f?.available!=='boolean'||f.available&&(typeof f.snapshot?.view_loaded_at!=='string'||f.snapshot.view_loaded_at.length>64||typeof f.snapshot.truncated!=='boolean')||!f.available&&f.snapshot!==null)throw new Error('invalid family');
 }
 return v;
}
