"""Read real Kubernetes state and probe real HTTP routes; never fabricate evidence."""
import argparse
import concurrent.futures
import json
import subprocess
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/evidence'
CTX = 'kind-sarseg-spinnaker'
NS = 'sarseg-rollouts'

def now():
    return datetime.now(timezone.utc).isoformat()

def kube(*args):
    return json.loads(subprocess.check_output(['kubectl', '--context', CTX, '-n', NS, *args, '-o', 'json'], text=True))

def probe(port):
    start = time.monotonic()
    req = urllib.request.Request(f'http://127.0.0.1:{port}/?ngsw-bypass=true', headers={'Connection': 'close', 'Cache-Control': 'no-cache'})
    try:
        response = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    except Exception as error:
        return {'status': 0, 'version': 'network-error', 'error': str(error), 'ms': round((time.monotonic()-start)*1000, 2)}
    with response:
        response.read()
        return {'status': response.status, 'version': response.headers.get('X-SARSEG-Version', 'unknown'), 'ms': round((time.monotonic()-start)*1000, 2)}

def snapshot(label, count=500, expected=None):
    result = {'label': label, 'startedAt': now(), 'resources': {}}
    for kind in ['rollouts', 'replicasets', 'pods', 'services', 'traefikservices', 'events']:
        result['resources'][kind] = kube('get', kind)
    for name, port in [('canary', 15080), ('bluegreen-active', 15081), ('bluegreen-preview', 15082)]:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            samples = list(pool.map(lambda _: probe(port), range(count)))
        counts = Counter((x['version'], x['status']) for x in samples)
        result[name] = {'count': count, 'responses': [{'version': v, 'status': s, 'count': n} for (v,s),n in sorted(counts.items())], 'p95ms': sorted(x['ms'] for x in samples)[int(.95*(count-1))]}
    result['completedAt'] = now()
    if expected is not None:
        canary = result['canary']
        actual = 100*sum(x['count'] for x in canary['responses'] if x['version']=='v2')/count
        result['validation'] = {'expectedV2Percent': expected, 'observedV2Percent': actual, 'tolerancePercentagePoints': 5, 'passed': abs(actual-expected)<=5 and all(x['status']==200 for x in canary['responses'])}
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    (EVIDENCE/(label+'.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k!='resources'},ensure_ascii=False))
    if expected is not None and not result['validation']['passed']:
        raise RuntimeError('Actual HTTP traffic did not match expected canary weight')

def monitor():
    output = EVIDENCE/'continuity.jsonl'
    while True:
        record = {'at': now(), 'canary': probe(15080), 'bluegreen-active': probe(15081)}
        with output.open('a',encoding='utf-8',newline='\n') as stream:
            stream.write(json.dumps(record)+'\n')
        time.sleep(.5)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('label')
    parser.add_argument('--count',type=int,default=500)
    parser.add_argument('--expected',type=int)
    args=parser.parse_args()
    if args.label=='monitor':monitor()
    else:snapshot(args.label,args.count,args.expected)
