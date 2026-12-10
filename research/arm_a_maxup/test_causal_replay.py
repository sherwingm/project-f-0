"""Focused tests for timing and missing-candle treatment."""
import pandas as pd
from causal_replay import replay, tick

CAL=['2025-01-02','2025-01-03','2025-01-06','2025-01-07','2025-01-08']
def bars(items):
    return pd.DataFrame([dict(t=t,o=o,h=h,volume=v) for t,o,h,v in items])

def test_decision_uses_open_not_future_close_and_next_minute_for_exit():
    days={'2025-01-02':bars([('09:16',10,10,1),('15:20',4,100,1),('15:21',3,300,1)])}
    result=replay(days,CAL,'2025-01-02','2025-01-08',100,'unknown')
    assert result['state']=='closed' and result['reason']=='0_stop'
    assert result['exit']==2.95 and result['peak_pct']<1000

def test_no_trade_at_decision_censors_without_using_carried_price():
    days={'2025-01-02':bars([('09:16',10,10,1),('15:20',4,4,0),('15:21',3,3,1)])}
    assert replay(days,CAL,'2025-01-02','2025-01-08',100,'unknown')['state']=='missing 15:20 decision'

def test_missing_next_minute_is_censored():
    days={'2025-01-02':bars([('09:16',10,10,1),('15:20',4,4,1),('15:21',3,3,0)])}
    assert replay(days,CAL,'2025-01-02','2025-01-08',100,'unknown')['state']=='missing 15:21 execution'

def test_rule_trade_does_not_force_t2_and_exits_at_t1():
    days={'2025-01-02':bars([('09:16',10,10,1),('15:20',9,9,1)]),
          '2025-01-03':bars([('15:20',9,9,1)]),
          '2025-01-06':bars([('09:20',8,8,1),('09:21',7,7,1),('15:20',9,9,1)]),
          '2025-01-07':bars([('15:20',9,9,1),('15:21',7,7,1)])}
    result=replay(days,CAL,'2025-01-02','2025-01-08',100,'unknown')
    assert result['state']=='closed' and result['reason']=='2_t_minus_1' and result['exit']==6.95
    assert tick('2025-11-02')==.05 and tick('2025-11-03')==.01
