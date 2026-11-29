import type {Family} from './snapshot_pages.ts';
import {validRow} from './snapshot_pages.ts';
export type Filters=Record<string,string>;
export type Result={format:string;family:Family;view_id:string;filters:Filters;matched:number;snapshot_count:number;ordering:string;loaded_at:string;coverage:{limit:number;truncated:boolean|null;selected_activations:unknown;selected_bindings_count:number|null};items:any[];next_cursor:string|null};
const token=(v:unknown):v is string=>typeof v==='string'&&/^[A-Za-z0-9_-]{1,512}$/.test(v);
export function filters(family:Family,values:Filters):Filters{
 const result:Filters={};
 for(const [key,value] of Object.entries(values)){
  if(!value)continue;
  if(key==='pid'){if(!/^[1-9][0-9]{0,9}$/.test(value)||Number(value)>(family==='process'?2147483647:4294967295))throw Error('Invalid process ID');}
  else if(key==='action'){if(family!=='process'||!['fork','exec','exit'].includes(value))throw Error('Invalid event type');}
  else if(key==='evaluation'){if(family==='process'||!['unevaluated','pending','matched','no_match','unable','error'].includes(value))throw Error('Invalid evaluation');}
  else if(key==='from'||key==='before'){if(!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$/.test(value)||!Number.isFinite(Date.parse(value))||Number(value.slice(0,4))<1||new Date(value).toISOString()!==value.slice(0,23)+'Z')throw Error('Invalid UTC time');}
  else throw Error('Invalid filter');
  result[key]=value;
 }
 if(result.from&&result.before&&result.from>=result.before)throw Error('The end time must be later than the start time');
 return Object.fromEntries(Object.entries(result).sort(([a],[b])=>a.localeCompare(b)));
}
export class SearchPages{
 private serial=0;private index=0;private trails:(string|null)[]=[null];private counts:number[]=[];private next:string|null=null;private view?:string;private total?:number;private metadata?:string;private applied:Filters={};
 readonly family:Family;
 constructor(family:Family){if(!['process','events','findings'].includes(family))throw Error();this.family=family;}
 get state(){return {previous:this.index>0,next:this.next!==null,page:this.counts.length?this.index+1:0};}
 reset(value:Filters={}){++this.serial;this.index=0;this.trails=[null];this.counts=[];this.next=null;this.view=undefined;this.total=undefined;this.metadata=undefined;this.applied=filters(this.family,value);}
 begin(move:'first'|'next'|'previous',value?:Filters){
  if(value!==undefined){if(move!=='first')throw Error();this.reset(value);}
  if(move==='next'&&!this.state.next||move==='previous'&&!this.state.previous)throw Error();
  const index=move==='first'?0:this.index+(move==='next'?1:-1),cursor=move==='next'?this.next:this.trails[index];
  const params=new URLSearchParams(this.applied);if(cursor)params.set('cursor',cursor);
  return {serial:++this.serial,index,cursor,query:params.toString(),filters:{...this.applied}};
 }
 current(ticket:{serial:number}){return ticket.serial===this.serial;}
 accept(ticket:ReturnType<SearchPages['begin']>,raw:any):Result|undefined{
  if(!this.current(ticket))return;
  const keys=['format','family','view_id','filters','matched','snapshot_count','ordering','loaded_at','coverage','items','next_cursor'].sort();
  if(!raw||typeof raw!=='object'||JSON.stringify(Object.keys(raw).sort())!==JSON.stringify(keys)||raw.format!=='hids.snapshot-search/1'||raw.family!==this.family||typeof raw.view_id!=='string'||!/^[0-9a-f]{32}$/.test(raw.view_id)||this.view!==undefined&&this.view!==raw.view_id)throw Error();
  if(!raw.filters||typeof raw.filters!=='object'||JSON.stringify(filters(this.family,raw.filters))!==JSON.stringify(ticket.filters)||JSON.stringify(filters(this.family,raw.filters))!==JSON.stringify(raw.filters))throw Error();
  const cap=this.family==='findings'?32:128,ordering=this.family==='process'?'storage_arrival_descending':this.family==='events'?'import_time_event_id_descending':'creation_time_finding_id_descending';
  if(!Number.isInteger(raw.matched)||!Number.isInteger(raw.snapshot_count)||raw.matched<0||raw.matched>raw.snapshot_count||raw.snapshot_count>cap||this.total!==undefined&&raw.matched!==this.total||raw.ordering!==ordering||typeof raw.loaded_at!=='string'||raw.loaded_at.length>64||!Number.isFinite(Date.parse(raw.loaded_at)))throw Error();
  if(!raw.coverage||raw.coverage.limit!==cap||!(this.family==='process'?typeof raw.coverage.truncated==='boolean':raw.coverage.truncated===null)||!Array.isArray(raw.items)||raw.items.length>20||raw.items.some((v:any)=>!validRow(this.family,v))||raw.next_cursor!==null&&!token(raw.next_cursor))throw Error();
  if(JSON.stringify(Object.keys(raw.coverage).sort())!==JSON.stringify(['limit','selected_activations','selected_bindings_count','truncated'])||(this.family==='process'?(!Array.isArray(raw.coverage.selected_activations)||raw.coverage.selected_activations.length>2||raw.coverage.selected_bindings_count!==null):(raw.coverage.selected_activations!==null||!Number.isInteger(raw.coverage.selected_bindings_count)||raw.coverage.selected_bindings_count<1||raw.coverage.selected_bindings_count>2)))throw Error();
  const metadata=JSON.stringify([raw.snapshot_count,raw.loaded_at,raw.coverage]);if(this.metadata!==undefined&&this.metadata!==metadata)throw Error();
  const count=this.counts.slice(0,ticket.index).reduce((a,b)=>a+b,0)+raw.items.length;
  if(count>raw.matched||(!raw.items.length&&(raw.matched!==0||ticket.index!==0||raw.next_cursor!==null))||(raw.next_cursor!==null)!==(count<raw.matched)||raw.next_cursor!==null&&(this.trails.slice(0,ticket.index+1).includes(raw.next_cursor)||raw.next_cursor===ticket.cursor))throw Error();
  this.index=ticket.index;this.trails=this.trails.slice(0,ticket.index);this.trails.push(ticket.cursor);this.counts=this.counts.slice(0,ticket.index);this.counts.push(raw.items.length);this.next=raw.next_cursor;this.total=raw.matched;this.view=raw.view_id;this.metadata=metadata;return raw;
 }
}
