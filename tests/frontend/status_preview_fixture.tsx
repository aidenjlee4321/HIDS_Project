// Copied unchanged into the private frontend test root; never a production entry.
import React,{useState} from 'react';
import {createRoot} from 'react-dom/client';
import {SourceStatusPanel} from './src/source_status_panel';
import type {StatusPreview} from './src/source_status';
import cases from './status_cases.json';
import './src/pilot.css';
function Preview(){
 const [name,setName]=useState('stopped'),[age,setAge]=useState(0);
 const snapshots=cases as Record<string,StatusPreview>;
 return <main className="dashboard-main"><h1>Collection-status design preview</h1><p>All data below is synthetic. This page connects to no HIDS service and cannot start collection.</p>
 <div>{Object.keys(snapshots).map(key=><button key={key} data-testid={'case-'+key} onClick={()=>{setName(key);setAge(0);}}>{key.replaceAll('_',' ')}</button>)}</div>
 <p><button onClick={()=>setAge(30)}>Make sample stale</button> <button onClick={()=>setAge(Number.NaN)}>Simulate invalid clock</button></p>
 <SourceStatusPanel snapshot={snapshots[name]} elapsedSeconds={age} preview/>
 </main>;
}
createRoot(document.getElementById('root')!).render(<Preview/>);
