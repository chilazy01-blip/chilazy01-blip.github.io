#!/usr/bin/env python3
"""Compare binary64 orientation with an integer oracle and Shewchuk predicates.

This is a small numerical counterexample, not a mesh-engine or performance test.
"""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import urllib.request

URL='https://www.cs.cmu.edu/afs/cs/project/quake/public/code/predicates.c'
EXPECTED_SOURCE_SHA256='f8662c3f407d1c1c5dcd4dd49ea8b8ddd801a71827d65734206ddc3741792029'
FLAGS=['-O2','-fPIC','-shared','-fno-fast-math','-ffp-contract=off']

def sign(value):
    return (value>0)-(value<0)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Previously downloaded original predicates.c')
    parser.add_argument('--output',type=Path,default=Path('predicate-evidence.json'))
    args=parser.parse_args()
    gcc=shutil.which('gcc')
    if not gcc:raise SystemExit('gcc is required to reproduce this check')
    if args.source:
        source=args.source.read_bytes()
    else:
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        source=opener.open(URL,timeout=30).read()
    assert hashlib.sha256(source).hexdigest()==EXPECTED_SOURCE_SHA256,'Source changed; review it before compiling'
    n=2**27
    fixtures=[
      ('rounding_counterexample',[[n,n-1],[n+1,n],[0,0]]),
      ('swapped_orientation',[[n+1,n],[n,n-1],[0,0]]),
      ('exactly_collinear',[[0,0],[1,1],[2,2]]),
      ('ordinary_triangle',[[0,0],[1,0],[0,1]])]
    results=[]
    with tempfile.TemporaryDirectory(prefix='mesh-predicate-check-') as tmp:
        c=Path(tmp)/'predicates.c';libpath=Path(tmp)/'predicates.so';c.write_bytes(source)
        subprocess.run([gcc,*FLAGS,str(c),'-o',str(libpath),'-lm'],check=True,capture_output=True)
        lib=ctypes.CDLL(str(libpath));lib.exactinit.argtypes=[];lib.exactinit.restype=None;lib.exactinit()
        point=ctypes.c_double*2
        for function in ['orient2dfast','orient2d']:
            fn=getattr(lib,function);fn.argtypes=[ctypes.POINTER(ctypes.c_double)]*3;fn.restype=ctypes.c_double
        for name,coordinates in fixtures:
            a,b,c=coordinates
            exact=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            naive=(float(a[0])-float(c[0]))*(float(b[1])-float(c[1]))-(float(a[1])-float(c[1]))*(float(b[0])-float(c[0]))
            points=[point(*p) for p in coordinates]
            fast=lib.orient2dfast(*points);adaptive=lib.orient2d(*points)
            assert sign(adaptive)==sign(exact),(name,adaptive,exact)
            results.append({'id':name,'points':coordinates,'exact_integer_determinant':exact,'python_binary64_determinant':naive,'c_fast_determinant':fast,'c_adaptive_determinant':adaptive,'expected_sign':sign(exact),'adaptive_sign':sign(adaptive)})
    assert results[0]['python_binary64_determinant']==0 and results[0]['c_fast_determinant']==0
    record={'title':'2D orientation: a binary64 counterexample','date':'2026-12-01','scope':'Four small orient2d fixtures; no meshing, performance or engineering reliability claim.','source_url':URL,'source_sha256':hashlib.sha256(source).hexdigest(),'compiler':subprocess.check_output([gcc,'--version'],text=True).splitlines()[0],'compiler_flags':FLAGS,'link_flags':['-lm'],'machine':platform.machine(),'python':platform.python_version(),'setup':'exactinit() called once before predicates; no fast-math or fused multiply-add contraction.','cases':results,'all_adaptive_signs_match_integer_oracle':True}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'cases':len(results),'exact':results[0]['exact_integer_determinant'],'naive':results[0]['python_binary64_determinant'],'adaptive':results[0]['c_adaptive_determinant'],'all_signs_match':True},ensure_ascii=False))

if __name__=='__main__':main()
