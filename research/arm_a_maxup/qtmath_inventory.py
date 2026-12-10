"""Create an explicit function inventory without claiming library utilities are strategies."""
import ast
from pathlib import Path
HERE=Path(__file__).resolve().parent
LIB=Path(r'C:\Users\sherw\Downloads\quant-trading-math-main\quant-trading-math-main\qtmath')
used={'sample_standard_error','vwap','twap','log_returns','autocorrelation','implied_vol','delta','gamma',
      'vega','theta','rho','black_scholes_call','breakeven_move','spread_bps','mid_price'}
sections={
 '01':'Probability utilities: no uniquely defined trading decisions; require a specified event, payoff and causal information.',
 '02':'Statistical and inference utilities: not trading rules. Sample standard error applied previously; other analyses require a defined hypothesis and appropriate independent units.',
 '03':'Portfolio and covariance utilities: require aligned portfolio returns, assets, holdings and sizing constraints.',
 '04':'Optimization and calculus utilities: require a defined objective, constraints and decision variables; option Taylor P&L additionally needs synchronized market inputs.',
 '05':'Time-series utilities: log returns and lag autocorrelation applied in the existing indicator research; other functions need a defined rule, fit and independent evaluation.',
 '06':'Stochastic models and simulations: require a calibrated model, parameters and a specified trading policy; simulated prices are not observed option fills.',
 '07':'Derivatives pricing: IV, Black–Scholes and Greeks computed from fetched spot/option candles under stated assumptions; remaining methods need puts, hedge data, or a separately specified policy.',
 '08':'Portfolio risk utilities: require a defined portfolio return series, capital allocation, benchmark and costs; not standalone signal strategies.',
 '09':'Microstructure: VWAP/TWAP approximations and recorded midpoint/spread applied. Size imbalance and market impact require synchronized order-book depth and execution data.',
 '10':'Research and ML: these evaluate or fit specified strategies and data, not independently specified entry/exit rules; HMM needs a chosen training and validation process.'}
lines=['# Downloaded quant-math function inventory','',
       'Inventory of public top-level functions in the supplied package. "Applied" means used in the current or prior Arm A research; it does not mean validated or independently tested as a strategy. All other functions are untested on these trades. The package unit tests are separate.', '']
count=0
for file in sorted(LIB.glob('level*.py')):
    tree=ast.parse(file.read_text(encoding='utf-8')); funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and not n.name.startswith('_')]
    count += len(funcs); level=file.name[5:7]
    lines += [f'## {file.stem} ({len(funcs)} functions)', '',sections[level],'']
    for n in funcs:
        doc=ast.get_docstring(n) or ''
        first=doc.splitlines()[0].replace('\n',' ').strip() if doc else 'No description.'
        lines.append(f'- `{n.name}` — {"applied to data" if n.name in used else "not tested on trades"}; {first}')
    lines.append('')
lines.insert(4,f'Total inventoried: {count}.')
(HERE/'QTMATH_FUNCTION_INVENTORY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('inventoried',count,'applied',sum(1 for f in LIB.glob('level*.py') for n in ast.parse(f.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name in used))
