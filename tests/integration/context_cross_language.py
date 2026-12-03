"""Synthetic closed-contract agreement; no OS targets or real context records."""
import copy
import json
import subprocess
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from engine.ingestion import context_contract as c
from tests.unit.test_context_contract import source,request,sample


def main():
    cases=[]
    def add(operation,value):cases.append(dict(operation=operation,value=value,source=source()))
    add('request',request());add('sample',sample())
    # Fixed-width native identifier checks must match the unchanged Python
    # grammar, including every character position and version/variant boundary.
    for key in ('source_id','activation_id','lifecycle_activation_id','generation','boot_id'):
        original=source()[key]
        for i in range(36):
            for character in ('0','4','8','a','f','G','-','_'):
                value=request();value['source'][key]=original[:i]+character+original[i+1:]
                test=dict(operation='request',value=value,source=copy.deepcopy(value['source']));cases.append(test)
    for size in (1,191,192,193,255,256,257,4095):
        v=sample();v['fields']['executable']['value']=c.executable_value(bytes([255])*size);add('sample',v)
    for outcome,state,consistency in [('unavailable','invalid','unknown'),('changed','changed','changed'),
                                      ('budget','budget','unknown'),('skipped_age','skipped_age','unknown')]:
        v=sample();v['outcome']=outcome;v['witness']['consistency']=consistency
        v['fields']={key:dict(state=state,value=None) for key in v['fields']}
        if outcome=='skipped_age':v['timing'].update(begin_ns='1250000001',end_ns='1250000002')
        if outcome=='budget':v['timing']['end_ns']='1020000002'
        add('sample',v)
    def scalars(value,path=()):
        if isinstance(value,dict):
            for key,item in value.items():yield from scalars(item,path+(key,))
        elif not isinstance(value,list):yield path
    for operation,base in [('request',request()),('sample',sample())]:
        for path in scalars(base):
            for replacement in (None,True,False,-1,1.5,[],{},'unknown'):
                value=copy.deepcopy(base);at=value
                for key in path[:-1]:at=at[key]
                at[path[-1]]=replacement;add(operation,value)
        for key in base:
            v=copy.deepcopy(base);del v[key];add(operation,v)
        v=copy.deepcopy(base);v['process']={};add(operation,v)
    expected=[]
    for test in cases:
        try:
            value=c.decode(c.c.dump(test['value']).encode(),request_frame=test['operation']=='request')
            (c.request if test['operation']=='request' else c.validate)(value,test['source'],'synthetic')
            expected.append(True)
        except c.c.Invalid:expected.append(False)
    raw=''.join(c.c.dump(test)+'\n' for test in cases)
    run=subprocess.run([sys.argv[1]],input=raw,text=True,capture_output=True,check=True,timeout=30)
    actual=[json.loads(line)['accepted'] for line in run.stdout.splitlines()]
    if actual!=expected:raise AssertionError([(i,e,actual[i] if i<len(actual) else None) for i,e in enumerate(expected) if i>=len(actual) or actual[i]!=e][:12])
    print(json.dumps(dict(synthetic_only=True,cases=len(cases),accepted=sum(expected),rejected=len(cases)-sum(expected))))

if __name__=='__main__':main()
