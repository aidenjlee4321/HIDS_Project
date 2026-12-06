const outcomes=['matched','no_match','unable','error'] as const;
const hex=(v:unknown)=>typeof v==='string'&&/^[0-9a-f]{64}$/.test(v);
const count=(v:unknown)=>typeof v==='number'&&Number.isSafeInteger(v)&&v>=0;
export type FindingPage={format:string;view_id:string;items:any[];next_cursor:string|null;truncated:boolean;omitted_missing_source:number;incomplete_bindings:number;evaluation_counts:Partial<Record<(typeof outcomes)[number],number>>};
export function findingPage(raw:any,previous?:FindingPage):FindingPage{
 const keys=['format','view_id','items','next_cursor','truncated','omitted_missing_source','incomplete_bindings','evaluation_counts'].sort();
 if(!raw||typeof raw!=='object'||Array.isArray(raw)||JSON.stringify(Object.keys(raw).sort())!==JSON.stringify(keys)||raw.format!=='hids.ssh.findings-view/1'||typeof raw.view_id!=='string'||!/^[0-9a-f]{32}$/.test(raw.view_id)||typeof raw.truncated!=='boolean'||!count(raw.omitted_missing_source)||!count(raw.incomplete_bindings))throw Error('Finding page unavailable');
 const counts=raw.evaluation_counts;
 // Counts are sparse in the existing server contract. Missing states mean zero
 // only inside a valid count object; a missing object does not report zero.
 if(!counts||typeof counts!=='object'||Array.isArray(counts)||Object.entries(counts).some(([key,value])=>!(outcomes as readonly string[]).includes(key)||!count(value)))throw Error('Finding counts unavailable');
 if(!Array.isArray(raw.items)||raw.items.length>20||raw.items.length>(counts.matched??0)||raw.next_cursor!==null&&(typeof raw.next_cursor!=='string'||!/^[A-Za-z0-9_-]{1,512}$/.test(raw.next_cursor)))throw Error('Finding page unavailable');
 const seen=new Set<string>();
 for(const item of raw.items){if(!item||!hex(item.finding_id)||!hex(item.event_key)||seen.has(item.finding_id))throw Error('Finding row unavailable');seen.add(item.finding_id);}
 if(previous&&(raw.view_id!==previous.view_id||raw.truncated!==previous.truncated||raw.omitted_missing_source!==previous.omitted_missing_source||raw.incomplete_bindings!==previous.incomplete_bindings||outcomes.some(key=>(counts[key]??0)!==(previous.evaluation_counts[key]??0))))throw Error('Finding snapshot changed');
 return raw;
}
