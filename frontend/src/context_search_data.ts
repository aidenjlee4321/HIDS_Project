import {contextReason} from './process_context_data.ts';
import {investigationPage} from './process_investigation_data.ts';
export const executableStates=['observed','denied','exited','changed','invalid','budget','skipped_age','unavailable_identity','not_observed'] as const;
export type ContextFilters=Record<string,string>;
export function contextFilters(values:ContextFilters){
 const out:ContextFilters={};
 for(const [key,value] of Object.entries(values).sort(([a],[b])=>a.localeCompare(b))){
  if(!['real_uid','effective_uid','executable_state'].includes(key)||typeof value!=='string')throw Error('Unknown filter');
  if(value==='')continue;
  if(key==='executable_state'){
   if(!(executableStates as readonly string[]).includes(value))throw Error('Choose a listed executable availability state');
  }else if(!/^(0|[1-9][0-9]{0,9})$/.test(value)||Number(value)>4294967295)throw Error('Enter a numeric UID from 0 to 4294967295 without spaces or leading zeroes');
  out[key]=value;
 }
 return out;
}
export function appliedContextFilters(values:ContextFilters){
 const labels:Record<string,string>={real_uid:'Sampled real UID',effective_uid:'Sampled effective UID',executable_state:'Executable availability'};
 return Object.entries(contextFilters(values)).map(([key,value])=>`${labels[key]}: ${key==='executable_state'?contextReason(value):value}`).join('; ')||'None';
}
export class ContextSearchPages{
 private serial=0;private index=0;private trails:(string|null)[]=[null];private counts:number[]=[];private ids:string[][]=[];private next:string|null=null;private metadata?:string;private applied:ContextFilters={};
 readonly view:string;
 constructor(view:string){this.view=view;}
 invalidate(){++this.serial;}
 reset(value:ContextFilters={}){const valid=contextFilters(value);++this.serial;this.index=0;this.trails=[null];this.counts=[];this.ids=[];this.next=null;this.metadata=undefined;this.applied=valid;}
 get state(){return {previous:this.index>0,next:this.next!==null,page:this.counts.length?this.index+1:0};}
 begin(move:'first'|'next'|'previous',value?:ContextFilters){
  if(value!==undefined){if(move!=='first')throw Error();this.reset(value);}
  if(move==='next'&&!this.state.next||move==='previous'&&!this.state.previous)throw Error();
  const index=move==='first'?0:this.index+(move==='next'?1:-1),cursor=move==='next'?this.next:this.trails[index];
  const params=new URLSearchParams(this.applied);if(cursor)params.set('cursor',cursor);
  return {serial:++this.serial,index,cursor,query:params.toString(),filters:{...this.applied}};
 }
 current(ticket:{serial:number}){return ticket.serial===this.serial;}
 accept(ticket:ReturnType<ContextSearchPages['begin']>,raw:any){
  if(!this.current(ticket))return;
  const keys=['format','family','view_id','filters','matched','snapshot_count','ordering','loaded_at','coverage','items','next_cursor'].sort();
  if(!raw||JSON.stringify(Object.keys(raw).sort())!==JSON.stringify(keys)||raw.format!=='hids.process.investigation-search/1'||raw.family!=='samples'||raw.view_id!==this.view||JSON.stringify(raw.filters)!==JSON.stringify(ticket.filters)||JSON.stringify(contextFilters(raw.filters))!==JSON.stringify(raw.filters))throw Error();
  if(!Number.isInteger(raw.matched)||!Number.isInteger(raw.snapshot_count)||raw.matched<0||raw.matched>raw.snapshot_count||raw.snapshot_count>128||raw.ordering!=='context_storage_arrival_descending'||typeof raw.loaded_at!=='string'||raw.loaded_at.length>64||!Number.isFinite(Date.parse(raw.loaded_at))||typeof raw.coverage?.truncated!=='boolean')throw Error();
  investigationPage({...raw,format:'hids.process.investigation-view/1',kind:'samples'},'samples',this.view);
  const metadata=JSON.stringify([raw.matched,raw.snapshot_count,raw.loaded_at,raw.coverage]);if(this.metadata!==undefined&&this.metadata!==metadata)throw Error();
  const count=this.counts.slice(0,ticket.index).reduce((a,b)=>a+b,0)+raw.items.length;
  if(count>raw.matched||(!raw.items.length&&(raw.matched!==0||ticket.index!==0||raw.next_cursor!==null))||(raw.next_cursor!==null)!==(count<raw.matched)||raw.next_cursor!==null&&(raw.next_cursor===ticket.cursor||this.trails.slice(0,ticket.index+1).includes(raw.next_cursor)))throw Error();
  const old=new Set(this.ids.slice(0,ticket.index).flat());if(raw.items.some((v:any)=>old.has(v.sample_id)))throw Error();
  this.index=ticket.index;this.trails=this.trails.slice(0,ticket.index);this.trails.push(ticket.cursor);this.counts=this.counts.slice(0,ticket.index);this.counts.push(raw.items.length);this.ids=this.ids.slice(0,ticket.index);this.ids.push(raw.items.map((v:any)=>v.sample_id));this.next=raw.next_cursor;this.metadata=metadata;return raw;
 }
}
