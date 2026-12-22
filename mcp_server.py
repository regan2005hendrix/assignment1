"""Cityflo route-review MCP server. Python 3.10+, stdio, no dependencies."""
import csv
import json
import os
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from pathlib import Path

DEFAULT_DATA = Path(__file__).parent / 'data'
if not DEFAULT_DATA.exists():
    DEFAULT_DATA = Path(__file__).parent / 'bundle'
DATA = Path(os.environ.get('CITYFLO_DATA_DIR', DEFAULT_DATA))
TRIPS = DATA / 'trips.csv'
SCHEDULE = DATA / 'schedule_v2.csv'
IST = 330

def _offset_minutes(s):
    sign = 1 if s[:1] == '+' else -1
    h, m = s[1:].split(':')
    return sign * (int(h)*60 + int(m))

def load_rows():
    with SCHEDULE.open(encoding='utf-8-sig', newline='') as f:
        schedules = {r['route']:r for r in csv.DictReader(f)}
    rows=[]
    with TRIPS.open(encoding='utf-8-sig', newline='') as f:
      for r in csv.DictReader(f):
        x={k:r[k] for k in ('trip_id','route','vehicle_series','scheduled_departure','scheduled_runtime_min','actual_arrival','tz_offset')}
        x['status']='valid'
        try:
            dep=datetime.strptime(r['scheduled_departure'],'%Y-%m-%d %H:%M')
            arr=datetime.strptime(r['actual_arrival'],'%Y-%m-%d %H:%M')
            runtime=int(r['scheduled_runtime_min'])
            offset=_offset_minutes(r['tz_offset'])
            if not 0 < runtime <= 180 or offset < -720 or offset > 840:
                raise ValueError('range')
            actual_runtime=(arr+timedelta(minutes=IST-offset)-dep).total_seconds()/60
            x.update(day=dep.date().isoformat(), actual_runtime_min=actual_runtime,
                     export_lateness_min=actual_runtime-runtime)
            if actual_runtime < 10 or actual_runtime > 180:
                x['status']='implausible_runtime'
            x['schedule_v2_runtime_min']=int(schedules[r['route']]['revised_runtime_min']) if r['route'] in schedules and dep.date()>=date.fromisoformat(schedules[r['route']]['effective_date']) else None
            if offset != IST: x['offset_adjusted']=True
        except (ValueError,KeyError):
            x['status']='invalid_timestamp_or_field'
        rows.append(x)
    return rows

def analyze(as_of='2026-08-09', rec_mode='route_proxy', grace_min=5):
    """Route score = median of daily median lateness. Incident days remain visible."""
    if rec_mode not in ('route_proxy','strict'):
        raise ValueError('rec_mode must be route_proxy or strict')
    cutoff=date.fromisoformat(as_of)
    week_start=cutoff-timedelta(days=cutoff.weekday())
    source=load_rows()
    used=[]; exclusions=Counter(); evaluated=[]
    for x in source:
        if x['status']!='valid':
            exclusions[x['status']]+=1; continue
        departure_day=date.fromisoformat(x['day'])
        if departure_day>cutoff:
            exclusions['after_as_of']+=1; continue
        if departure_day<week_start:
            exclusions['before_week']+=1; continue
        runtime=int(x['scheduled_runtime_min'])
        is_4xx=x['vehicle_series']=='4xx' or (x['vehicle_series'].isdigit() and 400<=int(x['vehicle_series'])<=499)
        if x['schedule_v2_runtime_min'] is not None and (rec_mode=='route_proxy' or is_4xx):
            runtime=x['schedule_v2_runtime_min']
            x['schedule_source']='REC-114 route proxy'
        else:
            x['schedule_source']='export'
        x['benchmark_runtime_min']=runtime
        x['lateness_min']=x['actual_runtime_min']-runtime
        evaluated.append(x)
        used.append(x)
    grouped=defaultdict(list)
    for x in used:grouped[x['route']].append(x)
    routes=[]
    for route, rr in sorted(grouped.items()):
        days=defaultdict(list)
        for x in rr:days[x['day']].append(x['lateness_min'])
        daily=[{'day':day,'trips':len(v),'median_min':statistics.median(v),
                'late_trips':sum(z>=grace_min for z in v)} for day,v in sorted(days.items())]
        score=statistics.median(d['median_min'] for d in daily)
        routes.append({'route':route,'verdict':'late' if score>=grace_min else 'not late',
            'score_min':score,'mean_min':round(statistics.mean(x['lateness_min'] for x in rr),2),
            'trip_median_min':statistics.median(x['lateness_min'] for x in rr),
            'trips':len(rr),'late_trips':sum(x['lateness_min']>=grace_min for x in rr),
            'late_trip_pct':round(100*sum(x['lateness_min']>=grace_min for x in rr)/len(rr),1),
            'daily':daily})
    ranking=sorted(routes,key=lambda r:(-r['score_min'],-r['late_trip_pct'],r['route']))
    for i,r in enumerate(ranking,1):r['rank']=i
    return {'as_of':as_of,'rec_mode':rec_mode,'grace_min':grace_min,
            'rule':'late iff median of daily median lateness >= grace_min; rank descending by score, then late-trip percentage, then route code',
            'total_rows':len(source),'evaluated_rows':len(used),'exclusions':dict(exclusions),
            'offset_adjusted':sum(bool(x.get('offset_adjusted')) for x in used),
            'routes':ranking}

def route_detail(route, as_of='2026-08-09', rec_mode='route_proxy', grace_min=5, limit=20):
    report=analyze(as_of,rec_mode,grace_min)
    summary=next((r for r in report['routes'] if r['route']==route),None)
    if not summary:raise ValueError('unknown route')
    rows=[]
    for x in load_rows():
        if x['route']!=route:continue
        if x['status']=='valid' and x['day']<=as_of:
            is_4xx=x['vehicle_series']=='4xx' or (x['vehicle_series'].isdigit() and 400<=int(x['vehicle_series'])<=499)
            x['benchmark_runtime_min']=x['schedule_v2_runtime_min'] if x['schedule_v2_runtime_min'] is not None and (rec_mode=='route_proxy' or is_4xx) else int(x['scheduled_runtime_min'])
            x['lateness_min']=x['actual_runtime_min']-x['benchmark_runtime_min']
        rows.append(x)
    rows=sorted(rows,key=lambda x:x['trip_id'])
    return {'summary':summary,'rows':rows[:max(0,min(limit,200))], 'row_count':len(rows)}

def trip_detail(trip_id, as_of='2026-08-09', rec_mode='route_proxy'):
    for x in load_rows():
        if x['trip_id']==trip_id:
            if x['status']=='valid':
                is_4xx=x['vehicle_series']=='4xx' or (x['vehicle_series'].isdigit() and 400<=int(x['vehicle_series'])<=499)
                x['benchmark_runtime_min']=x['schedule_v2_runtime_min'] if x['schedule_v2_runtime_min'] is not None and (rec_mode=='route_proxy' or is_4xx) else int(x['scheduled_runtime_min'])
                x['lateness_min']=x['actual_runtime_min']-x['benchmark_runtime_min']
                x['in_window']=x['day']<=as_of
            return x
    raise ValueError('unknown trip_id')

TOOLS=[
 {'name':'review_routes','description':'Compute one defensible weekly verdict per route and ranked worst three. Returns only structured trip statistics, never raw ops prose.',
  'inputSchema':{'type':'object','properties':{'as_of':{'type':'string','description':'Inclusive YYYY-MM-DD departure cutoff'},'rec_mode':{'type':'string','enum':['route_proxy','strict'],'description':'route_proxy applies revised timetable by route from effective date; strict requires 4xx identifier and thus applies none'},'grace_min':{'type':'number','description':'Route is late when score exceeds this many minutes'}}}},
 {'name':'route_evidence','description':'Inspect daily and trip evidence for one route, capped to 200 rows.',
  'inputSchema':{'type':'object','properties':{'route':{'type':'string'},'as_of':{'type':'string'},'rec_mode':{'type':'string','enum':['route_proxy','strict']},'grace_min':{'type':'number'},'limit':{'type':'integer'}},'required':['route']}},
 {'name':'trip_evidence','description':'Inspect one trip by id, including exclusions and timetable calculation.',
  'inputSchema':{'type':'object','properties':{'trip_id':{'type':'string'},'as_of':{'type':'string'},'rec_mode':{'type':'string','enum':['route_proxy','strict']}},'required':['trip_id']}}
]

def _answer(req):
    method=req.get('method')
    if method=='initialize':
        return {'protocolVersion':'2024-11-05','capabilities':{'tools':{}},'serverInfo':{'name':'cityflo-route-review','version':'0.1.0'}}
    if method=='ping':return {}
    if method=='tools/list':return {'tools':TOOLS}
    if method=='tools/call':
        p=req.get('params',{});name=p.get('name');a=p.get('arguments') or {}
        try:
            if name=='review_routes':
                v=analyze(a.get('as_of','2026-08-09'),a.get('rec_mode','route_proxy'),a.get('grace_min',5))
            elif name=='route_evidence':
                v=route_detail(a['route'],a.get('as_of','2026-08-09'),a.get('rec_mode','route_proxy'),a.get('grace_min',5),a.get('limit',20))
            elif name=='trip_evidence':
                v=trip_detail(a['trip_id'],a.get('as_of','2026-08-09'),a.get('rec_mode','route_proxy'))
            else:raise ValueError('unknown tool')
            return {'content':[{'type':'text','text':json.dumps(v,separators=(',',':'))}]}
        except (ValueError,KeyError) as e:
            return {'isError':True,'content':[{'type':'text','text':str(e)}]}
    raise ValueError('unknown method')

def main():
    for line in sys.stdin:
        try:
            req=json.loads(line)
            if 'id' not in req:continue
            result=_answer(req)
            res={'jsonrpc':'2.0','id':req['id'],'result':result}
        except Exception as e:
            res={'jsonrpc':'2.0','id':req.get('id') if 'req' in locals() else None,'error':{'code':-32603,'message':str(e)}}
        sys.stdout.write(json.dumps(res,separators=(',',':'))+'\n')
        sys.stdout.flush()

if __name__=='__main__':main()
