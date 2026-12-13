"""Regression checks for manual scroll and stale report-choice lifecycle."""
from pathlib import Path
import subprocess
import unittest
ROOT=Path(__file__).resolve().parents[1]
class PortalLifecycleTests(unittest.TestCase):
    def test_upward_scroll_does_not_reenable_follow_near_bottom(self):
        source=(ROOT/'apps/demo-kit/v4.js').read_text(encoding='utf-8')
        block=source.split('let following=true',1)[1].split('function live()',1)[0]
        script="""
const assert=require('node:assert/strict'),handlers={},nodes={};
let scrollY=900,innerHeight=1000;
const window={scrollY:900,addEventListener:(name,fn)=>handlers[name]=fn};
const document={documentElement:{scrollHeight:2000}};
const $=id=>nodes[id]||(nodes[id]={addEventListener:(name,fn)=>handlers[id+name]=fn,remove:()=>delete nodes[id]});
"""+'let following=true'+block+"""
handlers.wheel({deltaY:-10});scrollY=window.scrollY=850;handlers.scroll();
assert.equal(following,false,'moving up near bottom must stay manual');
scrollY=window.scrollY=999;handlers.scroll();assert.equal(following,true);
$('report-routing');handlers.textinput();assert.equal(nodes['report-routing'],undefined);
"""
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
    def test_new_and_retry_clear_previous_report_choice(self):
        source=(ROOT/'apps/demo-kit/v4.js').read_text(encoding='utf-8')
        new=source.split("$('newbtn').onclick=()=>{",1)[1].split("};$('nav-investigations')",1)[0]
        self.assertIn('clearReportChoice();',new)
        retry=source.split("$('retry-run').onclick=async()=>{",1)[1].split('let historyLoad',1)[0]
        self.assertIn("$('newbtn').click()",retry)
if __name__=='__main__':unittest.main()

