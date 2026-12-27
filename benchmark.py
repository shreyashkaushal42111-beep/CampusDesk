"""Run the fixed 25-question evaluation against the local model; no model judge."""
import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import json
import os
import platform
import statistics
import threading
import time
from campusdesk import ROOT, Retriever, ask, infer

def rss(pid):
    if os.name!='nt':
        try:
            import resource
            return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
        except ImportError: return None
    class PMC(ctypes.Structure):
        _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(s,ctypes.c_size_t) for s in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage']]
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    api=ctypes.WinDLL('psapi',use_last_error=True)
    api.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(PMC),wintypes.DWORD]
    handle=kernel.OpenProcess(0x1000|0x10,False,pid)
    if not handle: return None
    pm=PMC();pm.cb=ctypes.sizeof(pm)
    ok=api.GetProcessMemoryInfo(handle,ctypes.byref(pm),pm.cb)
    kernel.CloseHandle(handle)
    return pm.WorkingSetSize/2**20 if ok else None

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',default='comparison')
    p.add_argument('--methods',nargs='+',choices=['bm25','hybrid','focused'],default=['focused'])
    p.add_argument('--model-label',default=None)
    args=p.parse_args()
    if not args.model_label:
        args.model_label=json.loads((ROOT/'asset_manifest.json').read_text())['model_repo'].split('/')[-1]
    questions=json.loads((ROOT/'evaluation'/'questions.json').read_text())
    assert len(questions)==25
    assert [sum(q['difficulty']==d for q in questions) for d in ['easy','hard','not_in_document']]==[10,10,5]
    retriever=Retriever.load()
    server_pid=int((ROOT/'runtime'/'server.pid').read_text())
    # One separate warm-up; not included in the measured 50 requests.
    infer('What is the title of the programme?',retriever.search('Artificial Intelligence and Data Science programme','hybrid',k=2))
    rows=[]
    start=datetime.now(timezone.utc)
    for qi,q in enumerate(questions):
        # Alternate A/B order to reduce systematic warm-cache/order bias.
        methods=args.methods if qi%2==0 else list(reversed(args.methods))
        for method in methods:
            samples=[];stop=threading.Event()
            def sample():
                while not stop.is_set():
                    values=[rss(os.getpid()),rss(server_pid)]
                    if all(v is not None for v in values):samples.append(sum(values))
                    stop.wait(.05)
            worker=threading.Thread(target=sample,daemon=True);worker.start()
            try: result=ask(q['question'],retriever,method)
            finally: stop.set();worker.join()
            row={**q,**result,'peak_combined_rss_mib':round(max(samples),2) if samples else None,
                 'memory_samples':len(samples),'gold_page_retrieved':bool(set(q['gold_pages'])&{s['page'] for s in result['sources']}),
                 'correct':None,'hallucination':None,'grading_note':'Awaiting rubric review'}
            rows.append(row)
            path=ROOT/'evaluation'/f'{args.run_id}_raw.json'
            path.write_text(json.dumps({'started_utc':start.isoformat(),'updated_utc':datetime.now(timezone.utc).isoformat(),
                                       'hardware':{'os':platform.platform(),'processor':platform.processor(),'logical_cpus':os.cpu_count()},
                                       'model':args.model_label,'temperature':0,'seed':42,
                                       'chunk_words':160,'overlap_words':30,'top_k':5,'max_tokens':180,
                                       'retrieval_config':{'bm25':'160-word windows, 30 overlap, max 5 passages','hybrid':'160-word windows, 30 overlap, RRF, max 5 passages','focused':'Paragraph/table blocks, max 180 words, 30 overlap for long blocks, course scoping, max 5 passages; direct code lookup uses 1'},
                                       'memory_definition':'Peak sampled simultaneous working sets of evaluation Python process plus model server, every 50ms; browser excluded; not whole-system RAM.',
                                       'rows':rows},indent=2),encoding='utf-8')
            print(q['id'],method,result['elapsed_s'],row['peak_combined_rss_mib'],result['answer'].replace('\n',' ')[:190],flush=True)

if __name__=='__main__': main()
