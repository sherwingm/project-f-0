"""Exercise the combined index positions renderer with representative API responses."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

NODE = shutil.which('node')
PAGE = Path(__file__).resolve().parents[1] / 'templates' / 'index_trading.html'


def render(data, view='openPositionsSection()', strategy='all'):
    page = PAGE.read_text(encoding='utf-8')
    function = page[page.index('  const pc ='):page.index('\n  function xpSection()')]
    script = r'''
const D = JSON.parse(process.argv[1]);
const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const num = (v, dp=0) => v == null ? '—' : Number(v).toFixed(dp);
const day = d => d || '—';

''' + function + '\nselected = ' + json.dumps(strategy) + '; process.stdout.write(' + view + ');'
    return subprocess.check_output([NODE, '-e', script, json.dumps(data)], text=True, encoding='utf-8')


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_combines_tracks_and_distinguishes_shared_g1_and_xp_shadow():
    position = dict(expiry='2026-12-15', strike=26000, qty=65, paid=100,
                    mark=125, max_bid=150, unrealised_rs=900, bought_at='2026-12-10T09:35:00+05:30')
    data = dict(loaded=True, g1={'open': position}, g1c={'open': position},
                xp={'open': {**position, 'paid_sum': 180, 'target': {'at': '10:00'}}},
                nt={'open': position}, nts={'open': position})
    html = render(data)
    assert html.count('<tr><td><b>') == 5
    assert 'G1 / G1-F' in html and 'G1-C' in html and 'XP · shadow hold' in html
    assert 'Near Tighty · NIFTY' in html and 'Near Tighty · SENSEX' in html
    assert '₹180.00' in html and '₹900.00' in html


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_unavailable_sources_are_not_reported_as_closed():
    html = render(dict(loaded=True, g1={'open': None}, g1c=None,
                       xp={'error': 'not available'}, nt={'open': None}, nts={'open': None}))
    assert 'No open positions reported by the available strategies' in html
    assert 'Position data unavailable: G1-C, XP.' in html
    assert 'No open index positions.' not in html


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_g1f_skipped_and_missing_mark_not_displayed_as_zero():
    p = dict(expiry='2026-12-15', strike=26000, qty=65, paid=100,
             mark=None, max_bid=None, unrealised_rs=None, g1f_skip='VIX')
    html = render(dict(loaded=True, g1={'open': p}, g1c={'open': None}, xp={'open': None},
                       nt={'open': None}, nts={'open': None}))
    assert 'G1 · G1-F skipped' in html
    assert '₹—' not in html and html.count('—') >= 3

@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_filtered_signal_and_baseline_bands_do_not_leak():
    skipped = dict(score=6, signal='09:40', g1f_skip='VIX', net_rs=100)
    tracks = [dict(pod=name, bands=[dict(n=1, band='low')])
              for name in ('G1-F (main)', 'G1 (baseline)')]
    data = dict(loaded=True, g1=dict(today=skipped, trades=[skipped, dict(score=0, net_rs=-10)], tracks=tracks))
    html = render(data, 'g1Section() + closedDashboard()', 'g1f')
    assert '6/7' not in html and '0/7' not in html
    assert 'G1 (baseline)' not in html and 'G1-F (main)' in html
    assert '1 of 1' in html and '₹-10.00' in html
    assert '6/7' not in render(data, 'g1Section()', 'g1')


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_primary_scores_exclude_shadow_hold_and_count_g1_once():
    trade = dict(paid_sum=100, target={'at': '10:00'}, max_up_pct=150,
                 primary=dict(sold_sum=121, net_rs=200, net_pct=20))
    data = dict(loaded=True, xp={'open': dict(target={'at': '11:00'}, unrealised_rs=500), 'trades': [trade]},
                g1={'open': dict(unrealised_rs=50), 'trades': [dict(net_rs=-100, net_pct=-10)]},
                g1c={}, nt={}, nts={})
    html = render(data, 'closedDashboard()')
    assert '2 of 2' in html and '50.0 %' in html and '+5.0 %' in html
    assert '₹100.00' in html and '₹50.00' in html and '₹550.00' not in html
    assert '+21.0 %' in html and '+150.0 %' not in html

@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_g1f_forecast_separate_from_original_points():
    row = dict(day='2026-11-02', signal='09:32', score=3,
               het=dict(pct=42.3, days=1, down=5, n=8, mean_pct=-.15))
    data = dict(loaded=True, g1=dict(trades=[row]))
    html = render(data, 'g1Section() + closedDashboard()', 'g1f')
    assert '42.3 %' in html and '3/7' not in html and '5 of 8' in html
    row['g1f_skip'] = 'VIX'
    assert '42.3 %' not in render(data, 'g1Section() + closedDashboard()', 'g1')


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_forecast_paired_with_same_trade_and_actual_bid_before_rounding():
    trade = dict(day='2026-12-17', signal='09:32', score=5, paid=100, max_bid=149.99,
                 max_up_pct=50.0, net_pct=-10, net_rs=-650,
                 bought_at='2026-12-17T09:33:15+05:30', sold_at='2026-12-17T11:35:00+05:30',
                 het=dict(pct=55, computed_at='2026-12-27T18:00:00+05:30'))
    today = {k: trade[k] for k in ('day', 'signal', 'het')}
    data = dict(loaded=True, g1=dict(today=today, trades=[trade]))
    html = render(data, 'closedDashboard()', 'g1f')
    assert '55.0 %' in html and 'Reconstructed' in html
    assert '&lt;50%' in html and 'Missed +50%' in html and 'Hit +50%' not in html
    assert 'Reached +50%</small><b>0.0 %' in html
    trade['max_bid'] = 150
    trade['het']['computed_at'] = '2026-12-17T09:33:00+05:30'
    html = render(data, 'forecastPanel(latestForecast(D.g1))', 'g1f')
    assert 'Before entry' in html and 'Hit +50%' in html and '-10.0 %' in html
    trade['het']['computed_at'] = '2026-12-17T10:00:00+05:30'
    trade['max_up_pct'] = trade['max_bid'] = None
    html = render(data, 'closedDashboard()', 'g1f')
    assert 'During trade' in html and 'Hit +50%' not in html and 'Missed +50%' not in html


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_unscored_strategy_and_g1f_skip_have_no_forecast_or_result_labels():
    skipped = dict(score=2, g1f_skip='gap', max_up_pct=75, het=dict(pct=59.5))
    data = dict(loaded=True, g1=dict(trades=[skipped]), g1c=dict(trades=[dict(max_up_pct=55)]))
    html = render(data, 'closedDashboard()')
    assert '2/7' not in html and '+55.0 %' in html
    assert '59.5 %' not in html and 'Hit +50%' not in html and 'Missed +50%' not in html


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_open_buy_prices_include_lot_and_straddle_legs():
    call = dict(qty=65, paid=199.15, spot=25412.5)
    xp = dict(qty=65, paid_sum=125.80, paid=dict(CE=32.30, PE=93.50), open_px=25300)
    html = render(dict(loaded=True, g1c={'open': call}, xp={'open': xp}))
    assert '<th>Buy price</th><th>Buy time</th>' in html
    assert '₹199.15' in html and 'Lot cost ₹12944.75 before fees' in html
    assert '₹125.80' in html and 'CE ₹32.30 + PE ₹93.50' in html
    assert 'Lot cost ₹8177.00 before fees' in html
    assert 'Index at entry 25412.50' in html and '25300' not in html


@pytest.mark.skipif(NODE is None, reason='node is not installed')
def test_reconstructed_het_only_matches_exact_closed_g1f_trade():
    trade = dict(day="2026-12-15", signal="09:30", expiry="2026-12-22",
                 sold_at="2026-12-16T15:29:00+05:30", net_rs=9305.1, net_pct=76.99, max_up_pct=88)
    data = dict(loaded=True,g1=dict(trades=[trade]))
    html = render(data, "scoreHistory()", "g1f")
    assert "56.7 %" in html and "Reconstructed" in html and "88.0 %" in html and "9305.10" in html
    assert "56.7 %" in render(data, "closedDashboard()", "g1f")
    for changes in [dict(signal="09:31"), dict(expiry="2026-12-23"), dict(g1f_skip="gap"),
                    dict(sold_at=None), dict(het=dict(pct=44))]:
        data["g1"]["trades"] = [{**trade, **changes}]
        assert "56.7 %" not in render(data, "scoreHistory()", "g1f")
