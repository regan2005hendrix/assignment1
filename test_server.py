import json
import subprocess
import sys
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
                if i==3:
                    trip=json.loads(response['result']['content'][0]['text'])
                    self.assertEqual(trip['lateness_min'],-2)
                    self.assertTrue(trip['offset_adjusted'])

    def test_signed_schedule_and_window_change_ranking(self):
        proxy=m.analyze()
        strict=m.analyze(rec_mode='strict')
        friday=m.analyze(as_of='2026-08-07')
        self.assertEqual(proxy['total_rows'],5292)
        self.assertEqual(proxy['evaluated_rows'],5250)
        self.assertEqual([r['route'] for r in proxy['routes'][:3]],['R-26','R-33','R-27'])
        self.assertEqual(strict['routes'][0]['route'],'R-14')
        self.assertEqual(friday['routes'][2]['route'],'R-14')
        self.assertEqual(proxy['routes'][1]['verdict'],'late')
        self.assertEqual(m.trip_detail('T1-01691')['status'],'implausible_runtime')

    def test_no_raw_ops_text_in_output(self):
        out=json.dumps(m.analyze())
        self.assertNotIn('waterlogged',out)
        self.assertNotIn('complaint',out)

if __name__=='__main__':unittest.main()
