// Interpret only recorded approved fields. Unknown causes remain unknown.
export function parentContext(native:any):string {
 if(native?.what==='PROC_EVENT_EXEC'&&native.parent===null)return 'This execution notification does not include a parent process ID.';
 if(native?.parent&&native.parent.tgid===0)return 'The source supplied no positive parent process ID for this record.';
 return 'The record does not supply a parent process ID; the cause is not recorded.';
}
export function evaluationContext(state:unknown,reason:unknown,emptyPlan=false):string {
 if(state==='unevaluated')return emptyPlan?'No rule was selected in the recorded evaluation plan. The event has not been retrospectively evaluated.':'No evaluation result is recorded for this event in the snapshot.';
 if(state==='pending')return 'The recorded evaluation has not completed. This does not establish that an evaluation worker is currently running.';
 if(state==='matched'&&reason==='all_predicates_equal')return 'All configured predicates equaled their required values in this stored event.';
 if(state==='no_match'&&reason==='predicate_not_equal')return 'At least one configured predicate differed. This concerns only that rule, not the safety of the system.';
 if(state==='unable'&&reason==='source_profile_unavailable')return 'Required collector-profile evidence was unavailable to the evaluator. A more specific cause is not recorded.';
 if(state==='error'&&reason==='evaluation_failed')return 'The evaluation failed. Its underlying cause is not recorded here.';
 return 'A recognized detailed evaluation reason is not recorded here.';
}
export function matchConditions(record:any):{field:string;expected:unknown;observed:unknown;hasObserved:boolean}[]{
 if(!Array.isArray(record?.rule?.all_of))return [];
 return record.rule.all_of.slice(0,16).filter((v:any)=>v&&typeof v==='object'&&typeof v.field==='string'&&Object.hasOwn(v,'eq')).map((v:any)=>({field:v.field,expected:v.eq,observed:record.matched_values&&Object.hasOwn(record.matched_values,v.field)?record.matched_values[v.field]:undefined,hasObserved:!!record.matched_values&&Object.hasOwn(record.matched_values,v.field)}));
}
export function intervalValue(value:unknown,yes:string,no:string){return value===true?yes:value===false?no:'Not recorded';}
