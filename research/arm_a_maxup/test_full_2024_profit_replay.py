import pandas as pd
from full_2024_profit_replay import replay

CAL=['2025-01-02','2025-01-03','2025-01-06']
def day(items):return pd.DataFrame([dict(t=t,o=o,h=h,c=c,volume=v) for t,o,h,c,v in items])

def test_target_can_close_before_later_missing_baseline_decision():
    days={'2025-01-02':day([('09:16',10,10,10,1),('10:00',15.2,15.2,15.2,1),('10:01',15,15,15,1)])}
    assert replay(days,CAL,CAL[0],CAL[-1],100,'unknown','target')['reason']=='target'
    assert replay(days,CAL,CAL[0],CAL[-1],100,'unknown','baseline')['state']=='missing 15:20 decision'

def test_missing_decision_prevents_later_target():
    days={CAL[0]:day([('09:16',10,10,10,1)]),CAL[1]:day([('09:16',20,20,20,1)])}
    assert replay(days,CAL,CAL[0],CAL[-1],100,'unknown','target')['state']=='missing 15:20 decision'

def test_no_trigger_from_high_and_missing_fill_censors():
    days={CAL[0]:day([('09:16',10,20,10,1),('10:00',16,16,16,1),('10:01',16,16,16,0)])}
    r=replay(days,CAL,CAL[0],CAL[-1],100,'unknown','target')
    assert r['state']=='missing next candidate execution' and r['trigger_time']=='10:00'

def test_baseline_stop_precedes_1520_close_target():
    days={CAL[0]:day([('09:16',10,10,10,1),('15:20',4,20,20,1),('15:21',3,3,3,1)])}
    assert replay(days,CAL,CAL[0],CAL[-1],100,'unknown','target')['reason']=='0_stop'

def test_trail_only_after_arming():
    days={CAL[0]:day([('09:16',10,10,10,1),('10:00',16,16,16,1),('10:01',20,20,20,1),
        ('10:02',16,16,16,1),('10:03',15,15,15,1)])}
    r=replay(days,CAL,CAL[0],CAL[-1],100,'unknown','trail')
    assert r['reason']=='trail' and r['trigger_time']=='10:02' and r['exit']==14.95
