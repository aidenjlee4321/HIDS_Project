// Navigation metadata only: no bearer, row cache, prefetch, or new route.
export type Family='process'|'events'|'findings';
export type Move='first'|'next'|'previous';
export type Page={format:string;view_id:string;items:any[];next_cursor:string|null};
type Ticket={serial:number;index:number;cursor:string|null;path:string};
const paths:Record<Family,string>={process:'/v0/process/events',events:'/v0/history/events',findings:'/v0/history/findings'};
const cursor=(value:unknown):value is string=>typeof value==='string'&&/^[A-Za-z0-9_-]{1,512}$/.test(value);
const text=(value:unknown,max:number):value is string=>typeof value==='string'&&value.length<=max;
const hex=(value:unknown)=>typeof value==='string'&&/^[0-9a-f]{64}$/.test(value);
const pid=(value:unknown,max:number)=>typeof value==='number'&&Number.isInteger(value)&&value>0&&value<=max;
export function validRow(family:Family,value:any):boolean{
 if(!value||typeof value!=='object'||Array.isArray(value))return false;
 if(family==='process')return typeof value.event_id==='string'&&/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(value.event_id)&&['fork','exec','exit'].includes(value.action)&&pid(value.pid,2147483647)&&pid(value.tid,2147483647)&&text(value.observed_at,64);
 if(family==='events')return hex(value.event_id)&&pid(value.pid,4294967295)&&text(value.imported_at,64)&&['unevaluated','pending','matched','no_match','unable','error'].includes(value.evaluation_state)&&value.exe_preview!==null&&typeof value.exe_preview==='object'&&!Array.isArray(value.exe_preview)&&text(value.exe_preview.text,4096)&&typeof value.exe_preview.truncated==='boolean';
 return hex(value.finding_id)&&hex(value.event_id)&&text(value.explanation,4096);
}
export class SnapshotPages{
 private serial=0;private index=0;private trails:(string|null)[]=[null];private counts:number[]=[];private following:string|null=null;private view?:string;
 readonly family:Family;
 constructor(family:Family){if(!Object.hasOwn(paths,family))throw new Error('invalid family');this.family=family;}
 reset(){++this.serial;this.index=0;this.trails=[null];this.counts=[];this.following=null;this.view=undefined;}
 get state(){return {page:this.counts.length?this.index+1:0,previous:this.counts.length>0&&this.index>0,next:this.counts.length>0&&this.following!==null,offset:this.counts.slice(0,this.index).reduce((a,b)=>a+b,0)};}
 begin(move:Move):Ticket{
  if(!['first','next','previous'].includes(move)||move==='next'&&!this.state.next||move==='previous'&&!this.state.previous)throw new Error('page unavailable');
  const index=move==='first'?0:this.index+(move==='next'?1:-1),value=move==='next'?this.following:this.trails[index];
  return {serial:++this.serial,index,cursor:value,path:paths[this.family]+(value===null?'':'?cursor='+value)};
 }
 current(ticket:Ticket){return ticket.serial===this.serial;}
 accept(ticket:Ticket,value:unknown):Page|undefined{
  if(!this.current(ticket))return undefined;
  if(!value||typeof value!=='object'||Array.isArray(value))throw new Error('page unavailable');
  const v=value as Page;
  if(JSON.stringify(Object.keys(v).sort())!==JSON.stringify(['format','items','next_cursor','view_id'])||v.format!==(this.family==='process'?'hids.process.history-view/1':'hids.m4.history-view/1')||typeof v.view_id!=='string'||!/^[0-9a-f]{32}$/.test(v.view_id)||this.view!==undefined&&v.view_id!==this.view)throw new Error('page unavailable');
  if(!Array.isArray(v.items)||v.items.length>20||v.items.some(v=>!validRow(this.family,v))||v.next_cursor!==null&&!cursor(v.next_cursor))throw new Error('page unavailable');
  const count=this.counts.slice(0,ticket.index).reduce((a,b)=>a+b,0)+v.items.length,limit=this.family==='findings'?32:128;
  if(count>limit||(!v.items.length&&(ticket.index>0||v.next_cursor!==null))||v.next_cursor!==null&&(count>=limit||this.trails.slice(0,ticket.index+1).includes(v.next_cursor)||v.next_cursor===ticket.cursor))throw new Error('page unavailable');
  this.view=v.view_id;this.index=ticket.index;this.trails=this.trails.slice(0,ticket.index);this.trails.push(ticket.cursor);this.counts=this.counts.slice(0,ticket.index);this.counts.push(v.items.length);this.following=v.next_cursor;
  return v;
 }
}
