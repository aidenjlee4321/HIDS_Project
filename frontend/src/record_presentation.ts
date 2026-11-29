// Display existing approved fields only; no event-time conversion or enrichment.
export function processTitle(action:unknown,pid:unknown,tid:unknown):string {
  if(action==='fork')return pid===tid?'Process created':'Thread created';
  if(action==='exec')return 'Program executed';
  if(action==='exit')return pid===tid?'Process leader exited':'Thread exited';
  return 'Process event';
}
export function evaluationTitle(value:unknown):string {
  const names:Record<string,string>={unevaluated:'Not evaluated',pending:'Waiting for evaluation',matched:'Matched configured condition',no_match:'Did not match configured condition',unable:'Could not evaluate',error:'Evaluation error'};
  return typeof value==='string'&&Object.hasOwn(names,value)?names[value]:'Not recorded';
}
export function displayValue(value:unknown):string {
  return typeof value==='string'||typeof value==='number'?String(value):'Not recorded';
}
export function displayTime(value:unknown):string {
  if(typeof value!=='string')return 'Not recorded';
  const date=new Date(value);if(!Number.isFinite(date.getTime()))return 'Not recorded';
  return new Intl.DateTimeFormat('en',{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23',timeZone:'UTC'}).format(date)+' UTC';
}
export function pathPreview(value:unknown):{text:string;truncated:boolean} {
  if(typeof value!=='string'||value.length>16384)return {text:'Not recorded',truncated:false};
  try {
    const raw=Uint8Array.from(atob(value),ch=>ch.charCodeAt(0));let text:string;
    try{text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(raw);}
    catch{text=Array.from(raw,n=>n>=32&&n<127&&n!==92?String.fromCharCode(n):'\\x'+n.toString(16).padStart(2,'0')).join('');return shorten(text);}
    const escaped=Array.from(text,ch=>{
      const n=ch.codePointAt(0)!;
      if(ch==='\\')return '\\\\';
      if(/\p{C}/u.test(ch)||n===0x2028||n===0x2029)return n<256?'\\x'+n.toString(16).padStart(2,'0'):'\\u{'+n.toString(16)+'}';
      return ch;
    }).join('');return shorten(escaped);
  }catch{return {text:'Not recorded',truncated:false};}
}
function shorten(text:string){const chars=Array.from(text);return {text:chars.slice(0,256).join(''),truncated:chars.length>256};}
