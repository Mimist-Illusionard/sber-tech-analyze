"""In-memory gate model; local serialization only, not a distributed guarantee."""
from concurrent.futures import ThreadPoolExecutor
from threading import Lock,Barrier
import json
from pathlib import Path

class Gate:
    def __init__(self):self.version=0;self.capacity=1;self.entries={};self.lock=Lock()
    def approve(self,key,offer,version,units):
        with self.lock:
            payload=(offer,version,units)
            if key in self.entries:
                return 'IDEMPOTENT' if self.entries[key]['payload']==payload else 'KEY_CONFLICT'
            if version!=self.version:return 'STALE'
            if units>self.capacity:return 'INSUFFICIENT_CAPACITY'
            self.entries[key]={'payload':payload,'status':'approved_pending_submission'}
            self.capacity-=units;self.version+=1;return 'APPROVED'
    def unknown(self,key):
        with self.lock:self.entries[key]['status']='unknown';self.version+=1
    def release(self,key,confirmed):
        with self.lock:
            entry=self.entries[key]
            if entry['status']=='released':return 'IDEMPOTENT'
            if not confirmed:return 'RECONCILE_FIRST'
            entry['status']='released';self.capacity+=entry['payload'][2];self.version+=1;return 'RELEASED'

def main():
    g=Gate();barrier=Barrier(2)
    def worker(key):barrier.wait();return key,g.approve(key,key,0,1)
    with ThreadPoolExecutor(max_workers=2) as pool:out=dict(pool.map(worker,['A','B']))
    assert sorted(out.values())==['APPROVED','STALE']
    winner=next(k for k,v in out.items() if v=='APPROVED');loser=next(k for k,v in out.items() if v=='STALE')
    replay=g.approve(winner,winner,0,1);conflict=g.approve(winner,'different',0,1)
    retry=g.approve(loser,loser,g.version,1);g.unknown(winner)
    unknown=g.release(winner,False);assert g.capacity==0
    released=g.release(winner,True);assert g.capacity==1
    second_release=g.release(winner,True);assert g.capacity==1
    result=dict(parallel=sorted(out.values()),replay=replay,key_conflict=conflict,recheck=retry,unknown_release=unknown,confirmed_release=released,repeated_release=second_release,capacity_after=g.capacity)
    assert result=={'parallel':['APPROVED','STALE'],'replay':'IDEMPOTENT','key_conflict':'KEY_CONFLICT','recheck':'INSUFFICIENT_CAPACITY','unknown_release':'RECONCILE_FIRST','confirmed_release':'RELEASED','repeated_release':'IDEMPOTENT','capacity_after':1}
    expected=Path(__file__).with_name('gate-expected-results.json')
    if expected.exists():assert result==json.loads(expected.read_text(encoding='utf-8'))
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
