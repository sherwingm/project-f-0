"""Exercise the combined index positions renderer with representative API responses."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

NODE = shutil.which('node')
PAGE = Path(__file__).resolve().parents[1] / 'templates' / 'index_trading.html'


def render(data):
    page = PAGE.read_text(encoding='utf-8')
    function = page[page.index('  const sources = ['):page.index('\n  function g1Section()')]
    script = r'''
const D = JSON.parse(process.argv[1]);
const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const num = (v, dp=0) => v == null ? '—' : Number(v).toFixed(dp);
const day = d => d || '—';
const hm = d => d || '—';
const sg = v => v == null ? '—' : String(v);
''' + function + '\nprocess.stdout.write(openPositionsSection());'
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
