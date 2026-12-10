import pandas as pd
from minute_profit_capture import decision

def path(rows):
    return pd.DataFrame([dict(ts='2025-02-03T'+t+':00+05:30',o=o,h=h,c=c,volume=v) for t,o,h,c,v in rows])

def test_target_requires_close_and_executes_next_minute():
    data=path([('09:16',10,20,14,1),('09:17',14,15,15,1),('09:18',14,15,14,1)])
    r=decision(data,'2025-02-03','2025-02-03',10,'target')
    assert r['state']=='triggered' and r['trigger'][11:16]=='09:17' and r['exit']==13.95

def test_zero_volume_next_minute_censors_target():
    data=path([('09:16',10,15,15,1),('09:17',15,15,15,0)])
    assert decision(data,'2025-02-03','2025-02-03',10,'target')['state']=='missing next traded minute'

def test_trail_arms_then_triggers_after_fall():
    data=path([('09:16',10,15,15,1),('09:17',15,20,20,1),('09:18',20,20,16,1),('09:19',15,16,15,1)])
    r=decision(data,'2025-02-03','2025-02-03',10,'trail')
    assert r['state']=='triggered' and r['trigger'][11:16]=='09:18' and r['exit']==14.95

def test_baseline_exit_decision_has_priority_at_1520():
    data=path([('09:16',10,10,10,1),('15:20',10,20,20,1),('15:21',20,20,20,1)])
    assert decision(data,'2025-02-03','2025-02-03',10,'target')['state']=='baseline'
