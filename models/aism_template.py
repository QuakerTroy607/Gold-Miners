"""Shared builder for the per-company AISM Excel models (2025–2033).

Each company module passes a config dict to build(). Every output cell is a live
formula; inputs are blue, cross-sheet links green, key levers yellow-filled.
Run `python models/build_aism_models.py` to regenerate all workbooks, then
recalculate them (e.g. LibreOffice headless) so cached values are populated.
"""
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

FONT = 'Arial'
BLUE, BLACK, GREEN, GREY, WHITE = '0000FF', '000000', '008000', '808080', 'FFFFFF'
YELLOW = PatternFill('solid', fgColor='FFFF00')
KEYFILL = PatternFill('solid', fgColor='FFF2CC')
HEADFILL = PatternFill('solid', fgColor='1F3864')
SECFILL = PatternFill('solid', fgColor='D9E1F2')
TOP = Border(top=Side(style='thin', color='BFBFBF'))

F_OZ = '#,##0;(#,##0);-'
F_USDOZ = '$#,##0;($#,##0);-'
F_USDM = '$#,##0.0;($#,##0.0);-'
F_USD2 = '$0.00;($0.00);-'
F_FX = '0.000'
F_SH = '#,##0.0;(#,##0.0);-'
F_PCT = '0.0%;(0.0%);-'

YEARS = [str(y) for y in range(2025, 2034)]
COLS = [get_column_letter(i) for i in range(3, 3 + len(YEARS))]  # C..K
NOTE_COL = 'L'

# Shared gold price deck (US$/oz): same deck as the web app and the Talisker model.
GOLD_DECK = [
    ('2025', 3432, 3432, 3432, 'Actual: LBMA full-year 2025 average (US$3,431.54).'),
    ('2026', 4360, 4360, 4360, 'Near-complete-year estimate: LBMA Q1 ~$4,873, Q2 ~$4,506, Q3 ~$4,262; Q4 ~$3,800 assumed (spot ~$3,650 on Dec 11, 2026).'),
    ('2027', 3100, 3600, 4300, 'Assumption. Base ~ current spot; bull ~ Sep 2026 spot (US$4,300).'),
    ('2028', 2900, 3600, 4500, 'Assumption.'),
    ('2029', 2800, 3550, 4700, 'Assumption.'),
    ('2030', 2800, 3500, 4800, 'Assumption. Base settles at US$3,500.'),
    ('2031', 2800, 3500, 4900, 'Assumption.'),
    ('2032', 2800, 3500, 5000, 'Assumption.'),
    ('2033', 2800, 3500, 5000, 'Assumption. Bear ~ industry marginal cost.'),
]
GOLD_FACTS = [
    ('Gold spot', '~US$3,648/oz on Dec 11, 2026 (weekly loss ~3.7% after Fed hike)', 'CNBC, Dec 11, 2026',
     'https://www.cnbc.com/2026/12/11/gold-heads-for-weekly-loss-on-firm-dollar-fed-tightening-outlook.html'),
    ('Gold averages', '2025 LBMA avg US$3,431.54; 2026 Jan–Jul avg US$4,595.75', 'Kitco (LBMA survey coverage)',
     'https://www.kitco.com/news/article/2026-08-12/lbma-snapshot-survey-predicts-gold-price-average-near-4500oz-year-end'),
]
GENERIC_NOTES = [
    'AISM (all-in sustaining margin) = (gold price − AISC) × production × attributable share. It is before growth capex, exploration outside AISC, interest and tax; the memo section on the Model sheet bridges to free cash flow.',
    'AISM yield = AISM ÷ that year\'s fully diluted market cap in US$. FD is the all-in count (every option, warrant, RSU/PSU counted regardless of strike).',
    'Share price for estimate years is held at the latest price ("yield to a buyer today"). Overwrite the share price row to set your own path; dilution from equity issued or repurchased recalculates at that price.',
    'FD shares roll forward as prior FD + new shares (equity issued ÷ (price × (1 − discount)) × (1 + warrant coverage), or buybacks ÷ price) + SBC grants − out-of-the-money option/warrant expiries, unless a reported count is given.',
    'AISC is an input per year and does not move with the gold scenario. Royalties (and, for some companies, ore purchased at gold-linked prices) make real AISC rise and fall with gold, so the bear case overstates the margin squeeze and the bull case overstates the margin gain.',
    'Average corporate tax rate is an estimated effective cash rate applied to positive AISM, not the statutory rate.',
]


def _f(color=BLACK, bold=False, italic=False, size=10):
    return Font(name=FONT, color=color, bold=bold, italic=italic, size=size)


def _comment(cell, text):
    c = Comment(text, 'AISM model')
    c.width, c.height = 320, 150
    cell.comment = c


def _q(name):
    """Quoted sheet name for formulas."""
    return "'" + name.replace("'", "''") + "'"


STANDALONE_NAMES = dict(model='Model', scen='Scenario Summary', cap='Cap Structure', src='Sources & Notes')


def _hdr(ws, row, labels):
    for i, h in enumerate(labels):
        c = ws.cell(row=row, column=i + 1, value=h)
        c.font = _f(WHITE, bold=True)
        c.fill = HEADFILL
        c.alignment = Alignment(horizontal='left' if i in (0, len(labels) - 1) else 'right')


def build_gold_deck(wb, note, title='Gold Price Deck'):
    """Adds the shared gold price deck sheet; returns its range references."""
    gd = wb.create_sheet(title)
    gd['A1'] = 'Gold price deck (US$/oz)'; gd['A1'].font = _f(bold=True, size=14)
    gd['A2'] = note
    gd['A2'].font = _f(GREY, italic=True)
    for col, h in zip('ABCDE', ['Year', 'Bear', 'Base', 'Bull', 'Basis / source']):
        c = gd[f'{col}5']; c.value = h; c.font = _f(WHITE, bold=True); c.fill = HEADFILL
        c.alignment = Alignment(horizontal='left' if col in 'AE' else 'right')
    for i, (yr, bear, base, bull, note) in enumerate(GOLD_DECK):
        r = 6 + i
        gd[f'A{r}'] = yr; gd[f'A{r}'].font = _f(); gd[f'A{r}'].alignment = Alignment(horizontal='left')
        for col, v in zip('BCD', (bear, base, bull)):
            c = gd[f'{col}{r}']; c.value = v; c.font = _f(BLUE); c.number_format = F_USDOZ
        gd[f'E{r}'] = note; gd[f'E{r}'].font = _f(GREY, italic=True)
    gd.column_dimensions['A'].width = 10
    for col in 'BCD': gd.column_dimensions[col].width = 11
    gd.column_dimensions['E'].width = 110
    gd.freeze_panes = 'B6'
    q = _q(title)
    return dict(sheet=gd, years=f'{q}!$A$6:$A$14', vals=f'{q}!$B$6:$D$14', hdr=f'{q}!$B$5:$D$5')


def build_company(wb, cfg, names, deck, scenario_link=None):
    """Adds one company's Model, Scenario Summary, Cap Structure and Sources sheets (appended in that order).

    scenario_link: formula for the scenario lever (e.g. "='Comparison'!$C$5"); None = local drop-down.
    Returns row maps for building cross-company summaries.
    """
    sym = cfg['ccy']                       # e.g. 'C$' or '£'
    F_LOC = f'"{sym}"0.00;("{sym}"0.00);-'
    F_LOCM = f'"{sym}"#,##0.0;("{sym}"#,##0.0);-'
    bs_sym = 'US$' if cfg['bs_in_usd'] else sym
    F_BSM = F_USDM if cfg['bs_in_usd'] else F_LOCM
    DECK_YEARS, DECK_VALS, DECK_HDR = deck['years'], deck['vals'], deck['hdr']
    CAP, MODEL = _q(names['cap']), _q(names['model'])

    m = wb.create_sheet(names['model'])
    ss = wb.create_sheet(names['scen'])

    # ------------------------------------------------------------ Cap Structure
    cs = wb.create_sheet(names['cap'])
    cs['A1'] = 'Capital structure, market data & balance sheet'; cs['A1'].font = _f(bold=True, size=14)
    cs['A2'] = f'Share counts in millions; prices in {sym} ({cfg["listing"]}). Blue = input; black = formula.'
    cs['A2'].font = _f(GREY, italic=True)
    _hdr(cs, 4, [cfg['cap_asof'], 'Count (M)', f'Strike ({sym})', 'Expiry', 'Expiry year', 'Source / note'])
    assert 1 <= len(cfg['cap']) <= 8
    for i, (lab, cnt, k, exp, expy, src) in enumerate(cfg['cap']):
        r = 5 + i
        cs[f'A{r}'] = lab; cs[f'A{r}'].font = _f()
        cs[f'B{r}'] = cnt; cs[f'B{r}'].font = _f(BLUE); cs[f'B{r}'].number_format = '#,##0.00'
        if k is not None:
            cs[f'C{r}'] = k; cs[f'C{r}'].font = _f(BLUE); cs[f'C{r}'].number_format = F_LOC
        if exp:
            cs[f'D{r}'] = exp; cs[f'D{r}'].font = _f(BLUE); cs[f'D{r}'].alignment = Alignment(horizontal='right')
        if expy:
            cs[f'E{r}'] = expy; cs[f'E{r}'].font = _f(BLUE); cs[f'E{r}'].alignment = Alignment(horizontal='right')
        cs[f'F{r}'] = src; cs[f'F{r}'].font = _f(GREY, italic=True)
    cs['A13'] = 'All-in fully diluted shares (M)'; cs['A13'].font = _f(bold=True)
    cs['B13'] = '=SUM(B5:B12)'; cs['B13'].font = _f(bold=True); cs['B13'].number_format = '#,##0.00'; cs['B13'].border = TOP
    cs['F13'] = 'Every option, warrant and RSU/PSU counted regardless of strike. Used by the Model.'
    cs['F13'].font = _f(GREY, italic=True)
    cs['A14'] = 'Treasury-method fully diluted shares (M)'; cs['A14'].font = _f()
    cs['B14'] = '=B5+SUMPRODUCT((C6:C12<B19)*B6:B12*(1-C6:C12/B19))'; cs['B14'].number_format = '#,##0.00'
    cs['F14'] = 'In-the-money instruments only, net of exercise proceeds at the current price; blank strikes treated as zero-strike (reference only).'
    cs['F14'].font = _f(GREY, italic=True)
    if cfg.get('cap_excluded_note'):
        cs['A15'] = 'Excluded from FD'; cs['A15'].font = _f(GREY, italic=True)
        cs['F15'] = cfg['cap_excluded_note']; cs['F15'].font = _f(GREY, italic=True)

    _hdr(cs, 17, ['Market data', 'Value', '', '', '', 'Source / note'])
    mk = cfg['market']
    for r, lab, v, fmt, src in [
        (18, 'As-of date', mk['asof'], None, mk['asof_src']),
        (19, f'Share price ({sym})', mk['price'], F_LOC, mk['price_src']),
        (20, f'FX ({cfg["fx_label"]})', mk['fx'], F_FX, mk['fx_src']),
    ]:
        cs[f'A{r}'] = lab; cs[f'A{r}'].font = _f()
        cs[f'B{r}'] = v; cs[f'B{r}'].font = _f(BLUE); cs[f'B{r}'].alignment = Alignment(horizontal='right')
        if fmt: cs[f'B{r}'].number_format = fmt
        cs[f'F{r}'] = src; cs[f'F{r}'].font = _f(GREY, italic=True)
    cs['A21'] = f'FD market cap ({sym}M)'; cs['B21'] = '=B13*B19'; cs['B21'].number_format = F_LOCM
    cs['A22'] = 'FD market cap (US$M)'; cs['B22'] = '=B21/B20'; cs['B22'].number_format = F_USDM
    for r in (21, 22): cs[f'A{r}'].font = _f()

    _hdr(cs, 24, [f'Balance sheet ({cfg["bs_asof"]})', bs_sym + 'M', '', '', '', 'Source / note'])
    bs = cfg['bs']
    for r, lab, v, src in [(25, 'Cash & equivalents', bs['cash'], bs['cash_src']),
                           (26, 'Total debt', bs['debt'], bs['debt_src'])]:
        cs[f'A{r}'] = lab; cs[f'A{r}'].font = _f()
        if v is not None:
            cs[f'B{r}'] = v; cs[f'B{r}'].font = _f(BLUE); cs[f'B{r}'].number_format = F_BSM
        cs[f'F{r}'] = src; cs[f'F{r}'].font = _f(GREY, italic=True)
    cs['A27'] = f'Net cash / (net debt) ({bs_sym}M)'; cs['B27'] = '=N(B25)-N(B26)'; cs['B27'].number_format = F_BSM
    cs['A28'] = f'Enterprise value, all-in FD ({bs_sym}M)'
    cs['B28'] = '=B22-B27' if cfg['bs_in_usd'] else '=B21-B27'
    cs['B28'].number_format = F_BSM
    for r in (27, 28): cs[f'A{r}'].font = _f()

    _hdr(cs, 30, [cfg['ye_title'], 'Count (M)', '', '', '', 'Source / note'])
    assert 1 <= len(cfg['ye']) <= 4
    for i, (lab, v, src) in enumerate(cfg['ye']):
        r = 31 + i
        cs[f'A{r}'] = lab; cs[f'A{r}'].font = _f()
        cs[f'B{r}'] = v; cs[f'B{r}'].font = _f(BLUE); cs[f'B{r}'].number_format = '#,##0.00'
        cs[f'F{r}'] = src; cs[f'F{r}'].font = _f(GREY, italic=True)
    cs['A35'] = 'All-in fully diluted shares (M)'; cs['A35'].font = _f(bold=True)
    cs['B35'] = '=SUM(B31:B34)'; cs['B35'].font = _f(bold=True); cs['B35'].number_format = '#,##0.00'; cs['B35'].border = TOP
    cs.column_dimensions['A'].width = 44
    for col in 'BCDE': cs.column_dimensions[col].width = 12
    cs.column_dimensions['F'].width = 105

    # ------------------------------------------------------------ Model
    m['A1'] = cfg['title']; m['A1'].font = _f(bold=True, size=14)
    m['A2'] = cfg['subtitle']; m['A2'].font = _f(GREY, italic=True)
    m['A3'] = 'Legend: blue = hardcoded input · black = formula · green = link to another sheet · yellow fill = key lever · shaded rows = requested outputs'
    m['A3'].font = _f(GREY, italic=True)

    levers = [
        ('scenario', 'Gold price scenario', 'Base', None, True, 'Select Bear / Base / Bull (drop-down). Drives the gold price row from the Gold Price Deck sheet.'),
        ('attrib', 'Attributable share of production', cfg['attributable'], '0.0%', True, cfg['attributable_note']),
        ('disc', 'New equity issue discount to share price', cfg['issue_discount'], '0.0%', True, cfg['issue_discount_note']),
        ('wc', 'Warrant coverage on new equity', cfg['warrant_cov'], '0.0%', True, cfg['warrant_cov_note']),
    ]
    L = {}
    r = 5
    for key, lab, v, fmt, yellow, note in levers:
        m[f'A{r}'] = lab; m[f'A{r}'].font = _f()
        if key == 'scenario' and scenario_link:
            v, note = scenario_link, 'Linked to the scenario selector on the Comparison sheet (drives all models in this workbook).'
            m[f'D{r}'] = note
        c = m[f'C{r}']; c.value = v
        c.font = _f(GREEN if isinstance(v, str) and v.startswith('=') else BLUE, bold=key == 'scenario')
        if yellow: c.fill = YELLOW
        if fmt: c.number_format = fmt
        c.alignment = Alignment(horizontal='right')
        m[f'D{r}'] = note; m[f'D{r}'].font = _f(GREY, italic=True)
        L[key] = f'$C${r}'
        r += 1
    ref_rows = []
    for lab, v, note in cfg['tax_refs']:
        m[f'A{r}'] = lab; m[f'A{r}'].font = _f()
        c = m[f'C{r}']; c.value = v; c.font = _f(BLUE); c.number_format = '0.0%'; c.alignment = Alignment(horizontal='right')
        m[f'D{r}'] = note; m[f'D{r}'].font = _f(GREY, italic=True)
        ref_rows.append(f'C{r}')
        r += 1
    if cfg.get('tax_long_run'):
        lab, fn, note = cfg['tax_long_run']
        m[f'A{r}'] = lab; m[f'A{r}'].font = _f()
        m[f'C{r}'] = fn(*ref_rows); m[f'C{r}'].number_format = '0.0%'; m[f'C{r}'].alignment = Alignment(horizontal='right')
        m[f'D{r}'] = note; m[f'D{r}'].font = _f(GREY, italic=True)
        r += 1
    if not scenario_link:
        dv = DataValidation(type='list', formula1='"Bear,Base,Bull"', allow_blank=False)
        m.add_data_validation(dv); dv.add('C5')

    HR = r + 1
    m[f'A{HR}'] = 'Fiscal year (Dec YE)'; m[f'B{HR}'] = 'Unit'; m[f'{NOTE_COL}{HR}'] = 'Source / notes'
    for y, col in zip(YEARS, COLS):
        m[f'{col}{HR}'] = y
    for col in ['A', 'B'] + COLS + [NOTE_COL]:
        c = m[f'{col}{HR}']; c.font = _f(WHITE, bold=True); c.fill = HEADFILL
        c.alignment = Alignment(horizontal='left' if col in ('A', 'B', NOTE_COL) else 'right')
    m[f'A{HR + 1}'] = 'Basis'; m[f'A{HR + 1}'].font = _f(GREY, italic=True)
    for y, col in zip(YEARS, COLS):
        c = m[f'{col}{HR + 1}']; c.value = 'Actual' if y == '2025' else 'Estimate'
        c.font = _f(GREY, italic=True); c.alignment = Alignment(horizontal='right')
    m[f'{NOTE_COL}{HR + 1}'] = '2025 is reported; 2026 share price and FD count are latest reported, operating figures are estimates (year not closed).'
    m[f'{NOTE_COL}{HR + 1}'].font = _f(GREY, italic=True)

    R = {}
    cur = [HR + 3]

    def section(title):
        rr = cur[0]
        m[f'A{rr}'] = title
        for col in ['A', 'B'] + COLS + [NOTE_COL]:
            m[f'{col}{rr}'].fill = SECFILL; m[f'{col}{rr}'].font = _f(bold=True)
        cur[0] += 1

    def row(key, label, unit, values, fmt, note='', is_key=False, bold=False):
        rr = cur[0]; R[key] = rr
        m[f'A{rr}'] = label; m[f'B{rr}'] = unit
        m[f'A{rr}'].font = _f(bold=is_key or bold); m[f'B{rr}'].font = _f(GREY)
        for i, col in enumerate(COLS):
            prev = COLS[i - 1] if i else 'B'
            v = values(col, prev) if callable(values) else values[i]
            if v is None: continue
            c = m[f'{col}{rr}']; c.value = v; c.number_format = fmt
            c.alignment = Alignment(horizontal='right')
            is_formula = isinstance(v, str) and v.startswith('=')
            c.font = _f(GREEN if is_formula and '!' in v else (BLACK if is_formula else BLUE), bold=is_key or bold)
        m[f'{NOTE_COL}{rr}'] = note; m[f'{NOTE_COL}{rr}'].font = _f(GREY, italic=True)
        if is_key:
            for col in ['A', 'B'] + COLS:
                m[f'{col}{rr}'].fill = KEYFILL
        cur[0] += 1

    def gap():
        cur[0] += 1

    y = cfg['years']
    n = cfg['notes']
    attrib_label = 'AISM (all-in sustaining margin)' + (', attributable' if cfg['attributable'] < 1 else '')

    section('OPERATIONS')
    row('gold', 'Gold price (selected scenario)', 'US$/oz',
        lambda c, p: f'=INDEX({DECK_VALS},MATCH({c}${HR},{DECK_YEARS},0),MATCH({L["scenario"]},{DECK_HDR},0))',
        F_USDOZ, 'From Gold Price Deck sheet for the scenario in C5.')
    row('prod', 'Estimated annual production', 'oz', y['prod'], F_OZ, n['prod'], is_key=True)
    row('aisc', 'AISC', 'US$/oz', y['aisc'], F_USDOZ, n['aisc'], is_key=True)
    row('mpo', 'AISM per ounce', 'US$/oz', lambda c, p: f'={c}{R["gold"]}-{c}{R["aisc"]}', F_USDOZ, 'Gold price less AISC.')
    row('aism', attrib_label, 'US$M',
        lambda c, p: f'={c}{R["mpo"]}*{c}{R["prod"]}*{L["attrib"]}/1000000', F_USDM,
        '(Gold price − AISC) × production × attributable share (C6). Before growth capex, exploration outside AISC, interest and tax.',
        is_key=True)
    gap()

    section('VALUATION')
    price = [y['price_2025'], f"={CAP}!B19"] + [None] * 7
    row('price', 'Share price', sym, lambda c, p: price[COLS.index(c)] if COLS.index(c) < 2 else f'={p}{cur[0]}',
        F_LOC, n['price'], is_key=True)
    fx = [y['fx_2025'], f"={CAP}!B20"] + [None] * 7
    row('fx', 'FX', cfg['fx_label'], lambda c, p: fx[COLS.index(c)] if COLS.index(c) < 2 else f'={p}{cur[0]}',
        F_FX, n['fx'])
    row('pusd', 'Share price', 'US$', lambda c, p: f'={c}{R["price"]}/{c}{R["fx"]}', F_USD2, 'Share price ÷ FX.')
    row('eq', 'Net equity issued / (repurchased)', f'{sym}M', y['equity'], F_LOCM, n['equity'])
    row('ip', 'Issue price', sym, lambda c, p: f'={c}{R["price"]}*(1-{L["disc"]})', F_LOC,
        'Share price × (1 − issue discount); applies to new equity only.')
    row('new', 'New shares issued / (repurchased)', 'M shares',
        lambda c, p: (f'=IF(N({c}{R["eq"]})=0,0,IF({c}{R["eq"]}>0,'
                      f'{c}{R["eq"]}/{c}{R["ip"]}*(1+{L["wc"]}),{c}{R["eq"]}/{c}{R["price"]}))'),
        F_SH, 'Issuance: equity ÷ issue price × (1 + warrant coverage). Buybacks: amount ÷ share price.')
    row('sbc', 'SBC / equity-comp grants', 'M shares', y['sbc'], F_SH, n['sbc'])
    row('exp', 'Out-of-the-money option/warrant expiries', 'M shares',
        lambda c, p: (f"=-SUMPRODUCT(({CAP}!$E$5:$E$12={c}${HR})*"
                      f"({CAP}!$C$5:$C$12>{c}{R['price']})*{CAP}!$B$5:$B$12)"),
        F_SH, 'Instruments on the Cap Structure sheet with an expiry year drop out of FD if the share price is below their strike that year.')
    row('rep', 'Reported fully diluted shares', 'M shares', [f"={CAP}!B35", f"={CAP}!B13"] + [None] * 7,
        F_SH, n['reported_fd'])
    row('fd', 'Fully diluted shares (all-in)', 'M shares',
        lambda c, p: f'=IF(ISNUMBER({c}{R["rep"]}),{c}{R["rep"]},{p}{cur[0]}+{c}{R["new"]}+{c}{R["sbc"]}+{c}{R["exp"]})',
        F_SH, 'Reported count if given, else prior year + new/(repurchased) shares + SBC + expiries.', is_key=True)
    row('mcl', 'FD market cap', f'{sym}M', lambda c, p: f'={c}{R["fd"]}*{c}{R["price"]}', F_LOCM, 'FD shares × share price.', is_key=True)
    row('mcu', 'FD market cap', 'US$M', lambda c, p: f'={c}{R["mcl"]}/{c}{R["fx"]}', F_USDM, 'FD market cap ÷ FX.', is_key=True)
    row('yield', 'AISM yield on FD market cap', '%', lambda c, p: f'=IF({c}{R["mcu"]}>0,{c}{R["aism"]}/{c}{R["mcu"]},0)',
        F_PCT, 'AISM ÷ FD market cap (both US$).', is_key=True)
    gap()

    section('TAX')
    row('tax', 'Avg corporate tax rate (effective)', '%', y['tax'], F_PCT, n['tax'], is_key=True)
    row('taxm', 'Tax on AISM', 'US$M', lambda c, p: f'=MAX(0,{c}{R["aism"]})*{c}{R["tax"]}', F_USDM, 'Applied to positive AISM only.')
    row('ataism', 'After-tax AISM', 'US$M', lambda c, p: f'={c}{R["aism"]}-{c}{R["taxm"]}', F_USDM, '')
    row('atyield', 'After-tax AISM yield on FD market cap', '%',
        lambda c, p: f'=IF({c}{R["mcu"]}>0,{c}{R["ataism"]}/{c}{R["mcu"]},0)', F_PCT, '')
    gap()

    section('MEMO: CASH FLOW AFTER GROWTH CAPEX & SHAREHOLDER RETURNS')
    row('capex', 'Growth / non-sustaining capex', 'US$M', y['capex'], F_USDM, n['capex'])
    row('other', 'Exploration, interest & other costs outside AISC', 'US$M', y['other'], F_USDM, n['other'])
    row('ptcf', 'Pre-tax cash flow', 'US$M', lambda c, p: f'={c}{R["aism"]}-{c}{R["capex"]}-{c}{R["other"]}', F_USDM,
        'AISM − growth capex − other costs.')
    row('ctax', 'Cash taxes', 'US$M', lambda c, p: f'=MAX(0,{c}{R["ptcf"]})*{c}{R["tax"]}', F_USDM,
        'Avg corporate tax rate × positive pre-tax cash flow.')
    row('fcf', 'Free cash flow', 'US$M', lambda c, p: f'={c}{R["ptcf"]}-{c}{R["ctax"]}', F_USDM, '', bold=True)
    row('fcfy', 'FCF yield on FD market cap', '%', lambda c, p: f'=IF({c}{R["mcu"]}>0,{c}{R["fcf"]}/{c}{R["mcu"]},0)', F_PCT, '')
    row('div', 'Dividends paid', 'US$M', y['div'], F_USDM, n['div'])
    row('equsd', 'Net equity issued / (repurchased)', 'US$M', lambda c, p: f'=N({c}{R["eq"]})/{c}{R["fx"]}', F_USDM,
        'Net equity row converted at FX (2025–26 actuals sit in the reported share counts).')
    row('net', 'FCF − dividends + net equity', 'US$M', lambda c, p: f'={c}{R["fcf"]}-{c}{R["div"]}+{c}{R["equsd"]}', F_USDM,
        'Negative = shortfall funded from cash on hand or debt.')

    for key, by_year in cfg.get('comments', {}).items():
        for yr, text in by_year.items():
            _comment(m[f'{COLS[YEARS.index(yr)]}{R[key]}'], text)

    m.column_dimensions['A'].width = 46
    m.column_dimensions['B'].width = 12
    for col in COLS: m.column_dimensions[col].width = 11.5
    m.column_dimensions[NOTE_COL].width = 100
    m.freeze_panes = f'C{HR + 2}'
    m.print_area = f'A1:{COLS[-1]}{cur[0]}'  # numbers only; the notes column stays on screen
    m.print_title_rows = f'{HR}:{HR}'
    m.sheet_view.zoomScale = 90

    # ------------------------------------------------------------ Scenario Summary
    ss['A1'] = f'{cfg["short"]}: scenario summary, all three gold decks side by side'; ss['A1'].font = _f(bold=True, size=14)
    ss['A2'] = f'Every figure is a formula on the {names["model"]} and gold price deck sheets; production, AISC, attributable share, FD market cap and tax rate are shared across scenarios.'
    ss['A2'].font = _f(GREY, italic=True)
    ss['A4'] = 'US$ unless noted'; ss['B4'] = 'Scenario'
    for col in COLS:
        ss[f'{col}4'] = f'={MODEL}!{col}{HR}'
    for col in ['A', 'B'] + COLS:
        c = ss[f'{col}4']; c.font = _f(WHITE, bold=True); c.fill = HEADFILL
        c.alignment = Alignment(horizontal='left' if col in 'AB' else 'right')

    def gold(col, s):
        return f'INDEX({DECK_VALS},MATCH({col}$4,{DECK_YEARS},0),MATCH({s},{DECK_HDR},0))'

    def aism(col, s):
        return f'({gold(col, s)}-{MODEL}!{col}${R["aisc"]})*{MODEL}!{col}${R["prod"]}*{MODEL}!{L["attrib"]}/1000000'

    def after_tax(col, s):
        return f'({aism(col, s)}-MAX(0,{aism(col, s)})*{MODEL}!{col}${R["tax"]})'

    blocks = [
        ('gold', 'Gold price (US$/oz)', F_USDOZ, lambda c, s: f'={gold(c, s)}'),
        ('aism', attrib_label + ' (US$M)', F_USDM, lambda c, s: f'={aism(c, s)}'),
        ('yield', 'AISM yield on FD market cap', F_PCT, lambda c, s: f'=IF({MODEL}!{c}${R["mcu"]}>0,{aism(c, s)}/{MODEL}!{c}${R["mcu"]},0)'),
        ('ataism', 'After-tax AISM (US$M)', F_USDM, lambda c, s: f'={after_tax(c, s)}'),
        ('atyield', 'After-tax AISM yield on FD market cap', F_PCT, lambda c, s: f'=IF({MODEL}!{c}${R["mcu"]}>0,{after_tax(c, s)}/{MODEL}!{c}${R["mcu"]},0)'),
    ]
    SR = {}
    rr = 6
    for bkey, title, fmt, fn in blocks:
        ss[f'A{rr}'] = title
        for col in ['A', 'B'] + COLS:
            ss[f'{col}{rr}'].fill = SECFILL; ss[f'{col}{rr}'].font = _f(bold=True)
        rr += 1
        for scen in ['Bear', 'Base', 'Bull']:
            SR[(bkey, scen)] = rr
            ss[f'B{rr}'] = scen; ss[f'B{rr}'].font = _f()
            for col in COLS:
                c = ss[f'{col}{rr}']; c.value = fn(col, f'$B{rr}'); c.number_format = fmt
                c.font = _f(GREEN); c.alignment = Alignment(horizontal='right')
            rr += 1
        rr += 1
    ss[f'A{rr}'] = 'Shared inputs (from Model)'
    for col in ['A', 'B'] + COLS:
        ss[f'{col}{rr}'].fill = SECFILL; ss[f'{col}{rr}'].font = _f(bold=True)
    rr += 1
    for label, key, fmt in [('Estimated annual production (oz)', 'prod', F_OZ), ('AISC (US$/oz)', 'aisc', F_USDOZ),
                            (f'Share price ({sym})', 'price', F_LOC), ('Fully diluted shares (M)', 'fd', F_SH),
                            ('FD market cap (US$M)', 'mcu', F_USDM), ('Avg corporate tax rate', 'tax', F_PCT)]:
        ss[f'A{rr}'] = label; ss[f'A{rr}'].font = _f()
        for col in COLS:
            c = ss[f'{col}{rr}']; c.value = f'={MODEL}!{col}{R[key]}'; c.number_format = fmt
            c.font = _f(GREEN); c.alignment = Alignment(horizontal='right')
        rr += 1
    ss.column_dimensions['A'].width = 46
    ss.column_dimensions['B'].width = 10
    for col in COLS: ss.column_dimensions[col].width = 11.5
    ss.freeze_panes = 'C5'

    # ------------------------------------------------------------ Sources & Notes
    sn = wb.create_sheet(names['src'])
    sn['A1'] = f'{cfg["short"]}: sources, key facts & methodology'; sn['A1'].font = _f(bold=True, size=14)
    sn['A2'] = ('Compiled Dec 11, 2026 from search results of public releases and filings. '
                'Verify against the latest filings (SEDAR+, SEC EDGAR, LSE RNS) before relying on this.')
    sn['A2'].font = _f(GREY, italic=True)
    _hdr(sn, 4, ['Key fact', 'Value', 'Source', 'URL'])
    facts = cfg['facts'] + GOLD_FACTS
    for i, fact in enumerate(facts):
        rr = 5 + i
        for j, v in enumerate(fact):
            c = sn.cell(row=rr, column=j + 1, value=v); c.font = _f(GREY if j >= 2 else BLACK)
            c.alignment = Alignment(wrap_text=True, vertical='top')
    rr = 5 + len(facts) + 2
    sn[f'A{rr}'] = 'Methodology & caveats'; sn[f'A{rr}'].font = _f(bold=True, size=12)
    for i, t in enumerate(GENERIC_NOTES + cfg['method_notes']):
        c = sn[f'A{rr + 1 + i}']; c.value = f'{i + 1}. {t}'; c.font = _f()
        sn.merge_cells(f'A{rr + 1 + i}:D{rr + 1 + i}')
        c.alignment = Alignment(wrap_text=True, vertical='top')
        sn.row_dimensions[rr + 1 + i].height = 30
    sn.column_dimensions['A'].width = 34
    sn.column_dimensions['B'].width = 62
    sn.column_dimensions['C'].width = 42
    sn.column_dimensions['D'].width = 70

    return dict(R=R, HR=HR, L=L, SR=SR, names=names, cfg=cfg)


def finalize(wb):
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        ws.page_setup.orientation = 'landscape'
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        for line in ws.iter_rows():
            for c in line:
                if c.value is not None and c.font and c.font.name != FONT:
                    c.font = Font(name=FONT, size=10, bold=c.font.bold, italic=c.font.italic, color=c.font.color)
    wb.active = 0


def build(cfg, out_path):
    """Standalone single-company workbook: Model, Scenario Summary, Gold Price Deck, Cap Structure, Sources & Notes."""
    wb = Workbook()
    wb.remove(wb.active)
    deck = build_gold_deck(wb, 'Blue = editable input. The Model sheet pulls the scenario selected in Model!C5.')
    info = build_company(wb, cfg, STANDALONE_NAMES, deck)
    wb.move_sheet(deck['sheet'], offset=2)  # Model, Scenario Summary, Gold Price Deck, Cap Structure, Sources
    finalize(wb)
    wb.save(out_path)
    return info


def build_combined(cfgs, out_path, title, subtitle):
    """One workbook: Comparison sheet, shared Gold Price Deck, then each company's four sheets (prefixed by code)."""
    wb = Workbook()
    wb.remove(wb.active)
    comp = wb.create_sheet('Comparison')
    deck = build_gold_deck(wb, 'Blue = editable input. Every model in this workbook pulls the scenario selected in Comparison!C5.')
    infos = []
    for cfg in cfgs:
        code = cfg['code']
        names = dict(model=f'{code} Model', scen=f'{code} Scenarios', cap=f'{code} Cap Structure', src=f'{code} Sources')
        infos.append(build_company(wb, cfg, names, deck, scenario_link="='Comparison'!$C$5"))
    _build_comparison(comp, infos, deck, title, subtitle)
    finalize(wb)
    wb.save(out_path)
    return infos


def _build_comparison(ws, infos, deck, title, subtitle):
    ws['A1'] = title; ws['A1'].font = _f(bold=True, size=14)
    ws['A2'] = subtitle; ws['A2'].font = _f(GREY, italic=True)
    ws['A3'] = ('Legend: blue = input · black = formula · green = link to another sheet · yellow fill = selector. '
                'Every number below is a live link to the company model sheets in this workbook.')
    ws['A3'].font = _f(GREY, italic=True)

    ws['A5'] = 'Gold price scenario (drives all four models)'; ws['A5'].font = _f(bold=True)
    ws['C5'] = 'Base'; ws['C5'].font = _f(BLUE, bold=True); ws['C5'].fill = YELLOW
    ws['D5'] = 'Select Bear / Base / Bull. Feeds each company\'s Model!C5 and the year-by-year table below.'
    ws['A6'] = 'Year for scenario snapshot'; ws['A6'].font = _f()
    ws['C6'] = '2030'; ws['C6'].font = _f(BLUE); ws['C6'].fill = YELLOW
    ws['D6'] = 'Select a year (2025–2033) for the bear/base/bull snapshot table.'
    for c in ('C5', 'C6'): ws[c].alignment = Alignment(horizontal='right')
    for c in ('D5', 'D6'): ws[c].font = _f(GREY, italic=True)
    dv1 = DataValidation(type='list', formula1='"Bear,Base,Bull"', allow_blank=False)
    dv2 = DataValidation(type='list', formula1='"' + ','.join(YEARS) + '"', allow_blank=False)
    ws.add_data_validation(dv1); ws.add_data_validation(dv2); dv1.add('C5'); dv2.add('C6')

    def header(r, first, unit='Unit', last='Notes'):
        ws[f'A{r}'] = first; ws[f'B{r}'] = unit; ws[f'{NOTE_COL}{r}'] = last
        for y, col in zip(YEARS, COLS):
            ws[f'{col}{r}'] = y
        for col in ['A', 'B'] + COLS + [NOTE_COL]:
            c = ws[f'{col}{r}']; c.font = _f(WHITE, bold=True); c.fill = HEADFILL
            c.alignment = Alignment(horizontal='left' if col in ('A', 'B', NOTE_COL) else 'right')

    def band(r, text):
        ws[f'A{r}'] = text
        for col in ['A', 'B'] + COLS + [NOTE_COL]:
            ws[f'{col}{r}'].fill = SECFILL; ws[f'{col}{r}'].font = _f(bold=True)

    def link_row(r, label, unit, fn, fmt, note='', bold=False, fill=None):
        ws[f'A{r}'] = label; ws[f'A{r}'].font = _f(bold=bold)
        ws[f'B{r}'] = unit; ws[f'B{r}'].font = _f(GREY)
        for col in COLS:
            c = ws[f'{col}{r}']; c.value = fn(col); c.number_format = fmt
            c.font = _f(GREEN, bold=bold); c.alignment = Alignment(horizontal='right')
            if fill: c.fill = fill
        if fill:
            for col in ('A', 'B'): ws[f'{col}{r}'].fill = fill
        if note:
            ws[f'{NOTE_COL}{r}'] = note; ws[f'{NOTE_COL}{r}'].font = _f(GREY, italic=True)

    # ---- Table 1: selected scenario, year by year
    r = 8
    ws[f'A{r}'] = '1. Selected scenario, year by year'; ws[f'A{r}'].font = _f(bold=True, size=12)
    r += 1
    header(r, 'Selected scenario (C5)')
    ws.freeze_panes = None
    r += 1
    ws[f'A{r}'] = 'Basis'; ws[f'A{r}'].font = _f(GREY, italic=True)
    for y, col in zip(YEARS, COLS):
        c = ws[f'{col}{r}']; c.value = 'Actual' if y == '2025' else 'Estimate'
        c.font = _f(GREY, italic=True); c.alignment = Alignment(horizontal='right')
    r += 1
    link_row(r, 'Gold price', 'US$/oz',
             lambda c: f'=INDEX({deck["vals"]},MATCH({c}$9,{deck["years"]},0),MATCH($C$5,{deck["hdr"]},0))',
             F_USDOZ, 'Shared gold price deck (Gold Price Deck sheet).', bold=True)
    r += 1
    for info in infos:
        cfg, R, mq = info['cfg'], info['R'], _q(info['names']['model'])
        band(r, cfg['short'])
        ws[f'{NOTE_COL}{r}'] = cfg['key_risk']; ws[f'{NOTE_COL}{r}'].font = _f(GREY, italic=True)
        r += 1
        link_row(r, 'Annual production', 'koz', lambda c, R=R, mq=mq: f'={mq}!{c}{R["prod"]}/1000', '#,##0.0;(#,##0.0);-',
                 'Attributable share applied in AISM' if cfg['attributable'] < 1 else '')
        r += 1
        link_row(r, 'AISC', 'US$/oz', lambda c, R=R, mq=mq: f'={mq}!{c}{R["aisc"]}', F_USDOZ)
        r += 1
        link_row(r, 'AISM yield on FD market cap', '%', lambda c, R=R, mq=mq: f'={mq}!{c}{R["yield"]}', F_PCT,
                 bold=True, fill=KEYFILL)
        r += 2

    # ---- Table 2: AISM yield by scenario, all years
    r += 1
    ws[f'A{r}'] = '2. AISM yield on FD market cap by gold scenario'; ws[f'A{r}'].font = _f(bold=True, size=12)
    r += 1
    hdr2 = r
    header(r, 'All scenarios', 'Scenario')
    r += 1
    link_row(r, 'Gold price: Bear', 'US$/oz', lambda c: f'=INDEX({deck["vals"]},MATCH({c}${hdr2},{deck["years"]},0),1)', F_USDOZ)
    r += 1
    link_row(r, 'Gold price: Base', 'US$/oz', lambda c: f'=INDEX({deck["vals"]},MATCH({c}${hdr2},{deck["years"]},0),2)', F_USDOZ)
    r += 1
    link_row(r, 'Gold price: Bull', 'US$/oz', lambda c: f'=INDEX({deck["vals"]},MATCH({c}${hdr2},{deck["years"]},0),3)', F_USDOZ)
    r += 1
    for info in infos:
        cfg, SR, sq = info['cfg'], info['SR'], _q(info['names']['scen'])
        band(r, cfg['short'])
        r += 1
        for scen in ['Bear', 'Base', 'Bull']:
            link_row(r, f'AISM yield: {scen}', scen, lambda c, sr=SR[('yield', scen)], sq=sq: f'={sq}!{c}{sr}', F_PCT,
                     bold=scen == 'Base')
            r += 1
        r += 1

    # ---- Table 3: snapshot for the selected year
    r += 1
    ws[f'A{r}'] = '3. AISM yield snapshot for the year in C6'; ws[f'A{r}'].font = _f(bold=True, size=12)
    r += 1
    for col, h in zip(['A', 'B', 'C', 'D', 'E'], ['Company', 'Year', 'Bear', 'Base', 'Bull']):
        c = ws[f'{col}{r}']; c.value = h; c.font = _f(WHITE, bold=True); c.fill = HEADFILL
        c.alignment = Alignment(horizontal='left' if col == 'A' else 'right')
    r += 1
    ws[f'A{r}'] = 'Gold price (US$/oz)'; ws[f'A{r}'].font = _f(bold=True)
    ws[f'B{r}'] = '=$C$6'; ws[f'B{r}'].alignment = Alignment(horizontal='right')
    for i, col in enumerate(['C', 'D', 'E']):
        c = ws[f'{col}{r}']; c.value = f'=INDEX({deck["vals"]},MATCH($C$6,{deck["years"]},0),{i + 1})'
        c.number_format = F_USDOZ; c.font = _f(GREEN, bold=True); c.alignment = Alignment(horizontal='right')
    r += 1
    for info in infos:
        cfg, SR, sq = info['cfg'], info['SR'], _q(info['names']['scen'])
        ws[f'A{r}'] = cfg['short']; ws[f'A{r}'].font = _f()
        ws[f'B{r}'] = '=$C$6'; ws[f'B{r}'].alignment = Alignment(horizontal='right')
        for col, scen in zip(['C', 'D', 'E'], ['Bear', 'Base', 'Bull']):
            row_ = SR[('yield', scen)]
            c = ws[f'{col}{r}']
            c.value = f'=INDEX({sq}!$C${row_}:$K${row_},MATCH($C$6,{deck["years"]},0))'
            c.number_format = F_PCT; c.font = _f(GREEN, bold=scen == 'Base'); c.alignment = Alignment(horizontal='right')
        r += 1

    # ---- Table 4: market snapshot
    r += 1
    ws[f'A{r}'] = '4. Market snapshot (latest prices used in the models)'; ws[f'A{r}'].font = _f(bold=True, size=12)
    r += 1
    heads = ['Company', 'As of', 'Share price', 'FX per US$1', 'FD shares (M)', 'FD mkt cap (US$M)', 'Attributable']
    for col, h in zip(['A', 'B', 'C', 'D', 'E', 'F', 'G'], heads):
        c = ws[f'{col}{r}']; c.value = h; c.font = _f(WHITE, bold=True); c.fill = HEADFILL
        c.alignment = Alignment(horizontal='left' if col == 'A' else 'right')
    r += 1
    for info in infos:
        cfg, cq, mq = info['cfg'], _q(info['names']['cap']), _q(info['names']['model'])
        sym = cfg['ccy']
        ws[f'A{r}'] = f'{cfg["short"]} ({cfg["listing_short"]})'; ws[f'A{r}'].font = _f()
        cells = [('B', f'={cq}!B18', None), ('C', f'={cq}!B19', f'"{sym}"0.00'), ('D', f'={cq}!B20', F_FX),
                 ('E', f'={cq}!B13', F_SH), ('F', f'={cq}!B22', '$#,##0;($#,##0);-'), ('G', f'={mq}!{info["L"]["attrib"]}', '0%')]
        for col, fm, fmt in cells:
            c = ws[f'{col}{r}']; c.value = fm; c.font = _f(GREEN); c.alignment = Alignment(horizontal='right')
            if fmt: c.number_format = fmt
        r += 1

    # ---- Reading notes
    r += 1
    ws[f'A{r}'] = 'How to read this'; ws[f'A{r}'].font = _f(bold=True, size=12)
    notes = [
        'AISM = (gold price − AISC) × production (× attributable share for Endeavour). Yields are pre-tax; after-tax yields are on each company\'s Model and Scenarios sheets.',
        'Share prices are held at the latest price for every future year ("yield to a buyer today"). FD share counts move with buybacks (Endeavour, Mineros) and equity funding (Talisker\'s mill roughly doubles its count by 2028).',
        'AISC is a fixed input per year and does not move with the gold scenario. Aris and Mineros buy much of their ore at gold-linked prices, so their real bear-to-bull range is narrower than shown.',
        'To change an assumption, edit the blue cells on the relevant company\'s Model sheet (or the Gold Price Deck); this sheet updates automatically. Sources and flagged estimates are on each company\'s Sources sheet.',
    ]
    for i, t in enumerate(notes):
        rr = r + 1 + i
        c = ws[f'A{rr}']; c.value = f'{i + 1}. {t}'; c.font = _f()
        ws.merge_cells(f'A{rr}:{NOTE_COL}{rr}')
        c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.row_dimensions[rr].height = 28

    ws.column_dimensions['A'].width = 44
    ws.column_dimensions['B'].width = 12
    for col in COLS: ws.column_dimensions[col].width = 11.5
    ws.column_dimensions[NOTE_COL].width = 80
    ws.sheet_view.zoomScale = 90
