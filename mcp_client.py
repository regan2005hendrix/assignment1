"""Minimal MCP client for exercising the server through its public stdio protocol."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

def call(proc, number, method, params=None):
    req={'jsonrpc':'2.0','id':number,'method':method}
    if params is not None:req['params']=params
    proc.stdin.write(json.dumps(req)+'\n');proc.stdin.flush()
    response=json.loads(proc.stdout.readline())
    if response.get('id')!=number or 'error' in response:
        raise RuntimeError(response)
    return response['result']

def main():
    p=argparse.ArgumentParser()
    p.add_argument('tool',choices=['review_routes','route_evidence','trip_evidence'])
    p.add_argument('--arguments',default='{}')
    args=p.parse_args()
    with subprocess.Popen([sys.executable,str(Path(__file__).with_name('mcp_server.py'))],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as proc:
        init=call(proc,1,'initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'cityflo-cli','version':'0.1'}})
        assert init['serverInfo']['name']=='cityflo-route-review'
        proc.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n')
        proc.stdin.flush()
        tools=call(proc,2,'tools/list')['tools']
        assert args.tool in [t['name'] for t in tools]
        result=call(proc,3,'tools/call',{'name':args.tool,'arguments':json.loads(args.arguments)})
        if result.get('isError'):raise RuntimeError(result['content'])
        print(json.dumps(json.loads(result['content'][0]['text']),indent=2))

if __name__=='__main__':main()
