import {test} from 'node:test';
import assert from 'node:assert/strict';
import {processTitle,evaluationTitle,displayValue,displayTime,pathPreview} from '../../frontend/src/record_presentation.ts';

test('task exit labels never assert every thread has stopped',()=>{
 assert.equal(processTitle('exit',42,42),'Process leader exited');
 assert.equal(processTitle('exit',42,43),'Thread exited');
 assert.equal(processTitle('fork',42,42),'Process created');
 assert.equal(processTitle('fork',42,43),'Thread created');
 assert.equal(processTitle('exec',42,43),'Program executed');
});
test('evaluation labels preserve outcomes without a security verdict',()=>{
 assert.equal(evaluationTitle('unevaluated'),'Not evaluated');
 assert.equal(evaluationTitle('unable'),'Could not evaluate');
 assert.equal(evaluationTitle('matched'),'Matched configured condition');
 assert.equal(evaluationTitle('no_match'),'Did not match configured condition');
 assert.equal(evaluationTitle('__proto__'),'Not recorded');
});
test('lossless large integers remain strings; missing IDs are not invented',()=>{
 assert.equal(displayValue('18446744073709551615'),'18446744073709551615');
 assert.equal(displayValue(0),'0');assert.equal(displayValue(null),'Not recorded');
});
test('readable time declares UTC and refuses invalid or missing time',()=>{
 assert.match(displayTime('2026-11-14T12:34:56.123456Z'),/12:34:56 UTC$/);
 assert.equal(displayTime(null),'Not recorded');assert.equal(displayTime('invalid'),'Not recorded');
});
test('program previews preserve visible text but escape controls and bidi',()=>{
 const value=Buffer.from('/test/<img src=x>\u001b\u202e\\end','utf8').toString('base64');
 assert.deepEqual(pathPreview(value),{text:'/test/<img src=x>\\x1b\\u{202e}\\\\end',truncated:false});
 assert.equal(pathPreview(Buffer.from('\ufeffpath','utf8').toString('base64')).text,'\\u{feff}path');
});
test('invalid UTF-8 is escaped bytewise instead of silently replaced',()=>{
 assert.equal(pathPreview(Buffer.from([47,255,92,0]).toString('base64')).text,'/\\xff\\x5c\\x00');
 assert.equal(pathPreview('!').text,'Not recorded');
});
test('previews are bounded without discarding the original record',()=>{
 const value=Buffer.from('é'.repeat(300),'utf8').toString('base64');
 assert.deepEqual(pathPreview(value),{text:'é'.repeat(256),truncated:true});
});

test('midnight is 00 on the same UTC date, not an ambiguous 24 hour',()=>{
 assert.match(displayTime('2026-11-14T00:00:00.000000Z'),/00:00:00 UTC$/);
 assert.match(displayTime('2026-11-14T00:00:00.000000Z'),/Nov 14, 2026/);
});
