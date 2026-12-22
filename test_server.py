import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import mcp_server as m

class RouteReviewTests(unittest.TestCase):
    def test_protocol_and_drilldown(self):
        with subprocess.Popen([sys.executable, str(Path(__file__).with_name('mcp_server.py'))],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as p:
            for i, method, params in [(1,'initialize',{}),(2,'tools/list',{}),
                (3,'tools/call',{'name':'trip_evidence','arguments':{'trip_id':'T1-02864'}})]:
                p.stdin.write(json.dumps({'jsonrpc':'2.0','id':i,'method':method,'params':params})+'\n')
                p.stdin.flush()
                response=json.loads(p.stdout.readline())
                self.assertEqual(response['id'],i)
                self.assertIn('result',response)
                if i==1:
                    p.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n')
                    p.stdin.flush()
                if i==3:
                    trip=json.loads(response['result']['content'][0]['text'])
                    self.assertEqual(trip['lateness_min'],-2)
                    self.assertTrue(trip['offset_adjusted'])

    def test_schedule_proxy_and_window_change_ranking(self):
        proxy=m.analyze()
        strict=m.analyze(rec_mode='strict')
        friday=m.analyze(as_of='2026-08-07')
        self.assertEqual(proxy['total_rows'],5292)
        self.assertEqual(proxy['evaluated_rows'],5250)
        self.assertEqual(proxy['rec114']['explicit_4xx_rows'],0)
        self.assertEqual(proxy['rec114']['revised_rows'],188)
        self.assertEqual(proxy['rec114']['unknown_vehicle_rows_on_schedule_routes'],188)
        self.assertIn('unverified proxy',proxy['rec114']['interpretation_warning'])
        self.assertEqual(strict['rec114']['revised_rows'],0)
        self.assertIn('without explicit 4xx identity',strict['rec114']['interpretation_warning'])
        self.assertEqual([r['route'] for r in proxy['routes'][:3]],['R-26','R-33','R-27'])
        self.assertEqual(strict['routes'][0]['route'],'R-14')
        self.assertEqual(friday['routes'][2]['route'],'R-14')
        self.assertEqual(proxy['routes'][1]['verdict'],'late')
        self.assertEqual(m.trip_detail('T1-01691')['status'],'implausible_runtime')

    def test_route_detail_uses_same_friday_window_as_summary(self):
        detail=m.route_detail('R-27',as_of='2026-08-07',limit=200)
        self.assertTrue(detail['rows'])
        self.assertTrue(all('2026-08-03'<=r['day']<='2026-08-07' for r in detail['rows']))
        self.assertEqual(detail['summary']['trips'],sum(r['status']=='valid' for r in detail['rows']))

    def test_extra_private_columns_never_reach_any_tool(self):
        marker='PRIVATE_COMPLAINT_SENTINEL'
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'schedule_v2.csv').write_text('route,revised_runtime_min,effective_date,note\n',encoding='utf-8')
            (root/'trips.csv').write_text(
                'trip_id,route,vehicle_series,scheduled_departure,scheduled_runtime_min,actual_arrival,tz_offset,scheduled_lateness_min,rider_phone,complaint_text\n'
                'SAFE-1,R-01,01,2026-09-14 07:00,40,2026-09-14 07:46,+05:30,,PHONE_SENTINEL,'+marker+'\n',encoding='utf-8')
            env={**os.environ,'CITYFLO_DATA_DIR':directory}
            with subprocess.Popen([sys.executable,str(Path(__file__).with_name('mcp_server.py'))],
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=env) as p:
                for i,name,args in [(1,'review_routes',{'as_of':'2026-09-18'}),
                                    (2,'route_evidence',{'route':'R-01','as_of':'2026-09-18'}),
                                    (3,'trip_evidence',{'trip_id':'SAFE-1','as_of':'2026-09-18'})]:
                    req={'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':name,'arguments':args}}
                    p.stdin.write(json.dumps(req)+'\n');p.stdin.flush()
                    output=p.stdout.readline()
                    self.assertNotIn(marker,output)
                    self.assertNotIn('PHONE_SENTINEL',output)
                    result=json.loads(json.loads(output)['result']['content'][0]['text'])
                    if name=='review_routes':
                        self.assertEqual(result['evaluated_rows'],1)
                        self.assertEqual(result['routes'][0]['score_min'],6)

    def test_no_raw_ops_text_in_output(self):
        out=json.dumps(m.analyze())
        self.assertNotIn('waterlogged',out)
        self.assertNotIn('complaint',out)

if __name__=='__main__':unittest.main()
