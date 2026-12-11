"""Builds the per-company AISM Excel models from the shared template.

    python models/build_aism_models.py [output_dir]

All company figures were compiled on Dec 11, 2026 from search results of public
releases and filings; ESTIMATES are flagged in each config's notes/comments.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aism_template import build, build_combined  # noqa: E402

E = None  # blank cell (reported share count used instead)


# --------------------------------------------------------------------------- Talisker
TALISKER = dict(
    code='TSK', short='Talisker Resources', listing_short='TSX: TSK',
    key_risk='Mill build & financing (C$416M); FD shares ~double by 2028; PEA relies on Inferred resources.',
    file='Talisker_Resources_AISM_Model_2025-2033.xlsx',
    title='Talisker Resources Ltd. (TSX: TSK): AISM model, 2025–2033',
    subtitle='Bralorne Gold Project, British Columbia · US$ unless noted · prepared Dec 11, 2026 from company releases and filings; estimates flagged in notes and cell comments',
    ccy='C$', listing='TSX', fx_label='C$ per US$1',
    attributable=1.0, attributable_note='100% owned (Bralorne Gold Project).',
    issue_discount=0.10, issue_discount_note='Assumed discount on future equity raises.',
    warrant_cov=0.50, warrant_cov_note='Warrants per new share; matches the half-warrant units of the Mar 2026 financing. Warrants count toward all-in FD.',
    tax_refs=[
        ('BC mineral tax: net revenue rate (reference)', 0.13, 'BC Mineral Tax Act: 13% of net revenue once the cumulative tax account is recovered (2% of net current proceeds before that).'),
        ('Federal + BC corporate income tax (reference)', 0.27, '15% federal + 12% BC general rate.'),
    ],
    tax_long_run=('Long-run effective tax rate once tax pools are used up (reference)', lambda a, b: f'={a}+{b}*(1-{a})',
                  'Mineral tax is deductible for income tax. Per-year average rates step up toward this.'),
    years=dict(
        prod=[2445, 8500, 25000, 50000, 60000, 70000, 105000, 120000, 120000],
        aisc=[4200, 3400, 2957, 2957, 2957, 2600, 1850, 1782, 1782],
        price_2025=1.36, fx_2025=1.37,
        equity=[23.0, 52.1, 25, 75, 0, 0, 0, 0, 0],
        sbc=[E, E, 3, 3, 3, 3, 3, 3, 3],
        tax=[0, 0, 0.02, 0.02, 0.02, 0.02, 0.02, 0.10, 0.25],
        capex=[20, 25, 25, 70, 105, 80, 13, 0, 0],
        other=[12, 14, 10, 10, 10, 10, 10, 10, 10],
        div=[0] * 9,
    ),
    notes=dict(
        prod='2025A: FY2025 MD&A. 2026E: 4,884 oz to Aug 31 + est. Sep–Dec. 2027–29: PEA pre-mill ramp. 2030: mill commissioning. 2031+: PEA ~110 koz/yr LOM avg.',
        aisc='2025–26 ESTIMATED (not company-reported; pre-commercial production). 2027–29: PEA pre-expansion US$2,957. 2030: blend. 2031: ramp. 2032+: PEA post-expansion US$1,782.',
        price='2025: C$1.36 (Dec 17, 2025 close, ~year-end proxy). 2026: Dec 10, 2026 close. 2027+: held flat at current price (formula = prior year); overwrite to set your own path.',
        fx='2025: approx. year-end USD/CAD. 2026: current. 2027+: held flat.',
        equity='2025: C$23.0M Nov 2025 bought deal (other 2025 raises not captured). 2026: C$52.1M Mar 2026 units. 2027–28 ESTIMATED: C$100M alongside cash, pre-mill margin and ~US$75M project debt/stream (not modeled) for the C$416M mill.',
        sbc='ESTIMATED ~3M options/RSUs per year (~1% of FD).',
        reported_fd='2025: Jan 12, 2026 capital structure. 2026: Aug 2026 (latest reported). Blank = roll forward.',
        tax='ESTIMATED effective cash rate: ~0% while loss-making with exploration pools; 2% BC net-current-proceeds mineral tax during the build; rising toward the long-run rate as capex pools are used up.',
        capex='ESTIMATED. 2027–31 sum ≈ US$293M ≈ PEA initial capex C$416M at 1.42. 2025–26: Mustang development, ore sorter facility, ventilation.',
        other='ESTIMATED. 2026 includes ~30.9 km of resource-conversion drilling and PEA/MRE studies.',
        div='No dividend.',
    ),
    comments=dict(
        prod={'2025': "Actual: 2,445 oz produced in FY2025 (FY2025 MD&A, Mar 31, 2026). First gold sale Aug 2025; ore toll-milled at Nicola Mining's Craigmont mill, Merritt BC.",
              '2026': 'Estimate: ~4,884 oz produced to Aug 31, 2026 (Sep 14, 2026 operational update) + ~900 oz/month Sep–Dec (BK-9870 stoping, ventilation upgrade Oct 2026, DSO shipments to Taiwan via Ocean Partners).',
              '2027': 'PEA pre-mill ramp (~25 koz 2027, ~50 koz 2028, ~60 koz 2029) per third-party read of the Sep 21, 2026 Bralorne PEA. Requires the 750 tpd permit amendment (decision expected ~Jan 2027) and the ore sorting plant.',
              '2031': 'PEA: ~110 koz/yr average over 14-yr LOM from mill commissioning (17.6 yrs incl. ramp). Mill start-up expected late 2030 / early 2031.'},
        aisc={'2025': 'ESTIMATE. Talisker does not report AISC (not in commercial production).',
              '2026': 'ESTIMATE. Not company-reported.',
              '2027': 'Bralorne PEA (Sep 21, 2026): pre-expansion AISC US$2,957/oz; LOM US$1,914/oz; post-expansion US$1,782/oz; total cash cost US$1,553/oz.'},
        price={'2025': 'Dec 17, 2025 TSX close (Stockwatch). Exact Dec 31, 2025 close not found.'},
        fx={'2025': 'Approximate USD/CAD at year-end 2025. ESTIMATE.'},
    ),
    cap_asof='Latest reported (Aug 2026)',
    cap=[
        ('Basic shares outstanding', 206.936576, None, None, None, 'Stockwatch, Aug 25, 2026 (206,965,330 issued); Simply Wall St (206,936,576).'),
        ('Warrants: TSK.WT.A (Mar 2026 units)', 13.624999, 2.70, '10-Mar-2028', '2028', 'TSX listing of warrants; issued with Mar 10, 2026 C$2.00 unit financing (half-warrant per unit).'),
        ('Warrants: other', 26.230427, 1.10, 'various', None, 'Total warrants 39.86M per Simply Wall St (Aug 2026). Strike is an ESTIMATED weighted average.'),
        ('Stock options', 4.0715, 0.80, 'various', None, 'Simply Wall St (Aug 2026). Strike is an ESTIMATED weighted average.'),
        ('RSUs', 3.320005, None, None, None, 'Simply Wall St (Aug 2026).'),
    ],
    market=dict(asof='2026-12-10', asof_src='TSX close.', price=0.55,
                price_src='6ix.com: C$0.55 close Dec 10, 2026 (C$0.57 Dec 8). 52-week range C$0.51–2.35.',
                fx=1.42, fx_src='Approx. USD/CAD, Q4 2026 (~1.40–1.42; Finder 1.402 Nov 5, exchange-rates.org 1.425 Oct 4).'),
    bs_in_usd=False, bs_asof='latest reported',
    bs=dict(cash=43.5, cash_src='Latest 2026 figure found (~C$43.5M); Q2 2026 was C$49.75M. Verify against Q3 2026 MD&A.',
            debt=4.0, debt_src='Q2 2026: C$3.89M (loans C$1.81M + leases C$2.08M). C$11M equipment facility (14%) largely undrawn.'),
    ye_title='Year-end 2025 proxy (Jan 12, 2026)',
    ye=[('Common shares', 177.6, 'Talisker corporate presentation, Jan 2026 (capital structure as of Jan 12, 2026).'),
        ('Warrants', 26.7, 'Same.'), ('Options & RSUs', 8.9, 'Same.')],
    facts=[
        ('FY2025 gold production', '2,445 oz (24,731 t processed; 74,418 t mined)', 'FY2025 MD&A & AIF, Mar 31, 2026', 'https://www.taliskerresources.com/site/assets/files/10085/tsk-q4-2025-mda-final.pdf'),
        ('2026 production to Aug 31', '~4,884 oz from 19,014 t at 7.99 g/t; 5,558 oz sold', 'Operational update, Sep 14, 2026', 'https://www.globenewswire.com/news-release/2026/09/14/3360922/0/en/talisker-provides-2026-operational-update.html'),
        ('PEA after-tax NPV5 / IRR', 'C$1,048M / 31.3% at US$3,500/oz; C$1,876M / 67.2% at US$4,300/oz', 'Bralorne PEA release, Sep 21, 2026', 'https://www.globenewswire.com/news-release/2026/09/21/3365918/0/en/talisker-announces-preliminary-economic-assessment-for-the-bralorne-gold-project-highlighting-c-1-0-billion-after-tax-npv5-and-31-3-irr-at-a-base-case-gold-price-of-us-3-500-oz-at-.html'),
        ('PEA capex', 'Initial C$416M; sustaining C$782M', 'Bralorne PEA release, Sep 21, 2026', 'https://www.globenewswire.com/news-release/2026/09/21/3365918/0/en/talisker-announces-preliminary-economic-assessment-for-the-bralorne-gold-project-highlighting-c-1-0-billion-after-tax-npv5-and-31-3-irr-at-a-base-case-gold-price-of-us-3-500-oz-at-.html'),
        ('PEA production & AISC', '~110 koz/yr avg, 14-yr LOM from mill (17.6 yrs incl. ramp); AISC pre-expansion US$2,957, LOM US$1,914, post-expansion US$1,782/oz', 'Bralorne PEA release, Sep 21, 2026', 'https://www.nasdaq.com/press-release/talisker-announces-preliminary-economic-assessment-bralorne-gold-project-highlighting'),
        ('PEA pre-mill ramp & mill timing', '~25 koz 2027, ~50 koz 2028, ~60 koz 2029; mill start-up late 2030 / early 2031', 'Third-party analysis (Discovery Alert, Dec 2026), not the PEA itself', 'https://discoveryalert.com/analysis/talisker-resources-bralorne-production-tests-december-2026/'),
        ('2026 Mineral Resource (eff. Dec 31, 2025)', 'M&I 206,300 oz at 8.91 g/t; Inferred 3,151,000 oz at 8.73 g/t; 2.3 g/t cut-off; US$3,200/oz', '2026 Mineral Resource Statement / NI 43-101 (Jun 26, 2026)', 'https://investingnews.com/talisker-announces-2026-mineral-resource-statement-for-the-bralorne-gold-project/'),
        ('Mar 2026 financing', '26.0M units at C$2.00 (C$52.1M); half-warrant at C$2.70 to Mar 10, 2028', 'Closing release, Mar 10, 2026', 'https://www.rohstoff-welt.de/news/725424--Talisker-Announces-Closing-of-Bought-Deal-Private-Placement-for-Gross-Proceeds-of-52.1-Million.html'),
        ('Capital structure (Aug 2026)', '206.94M shares; 39.86M warrants; 4.07M options; 3.32M RSUs; 254.18M FD', 'Simply Wall St narrative (Aug 2026); Stockwatch Aug 25, 2026', 'https://www.simplywall.st/narratives/dmzaw9nw-if-gold-reaches-dollar4000-per-oz'),
        ('Capital structure (Jan 12, 2026)', '177.6M shares; 26.7M warrants; 8.9M options & RSUs', 'Corporate presentation, Jan 2026', 'https://www.taliskerresources.com/site/assets/files/9998/talisker_resources_corporate_presentation_january_2026_lcd.pdf'),
        ('Share price', 'C$0.55 (Dec 10, 2026); C$1.36 (Dec 17, 2025)', '6ix.com; Stockwatch', 'https://6ix.com/stock/tsx-tsk/talisker-resources-ltd'),
    ],
    method_notes=[
        'The base case leans on the Sep 2026 PEA, which relies substantially on Inferred resources and has no mineral reserves behind it. The 2026 run-rate (~8.5 koz) is well below the 2027 PEA ramp (25 koz), so out-year yields assume the mill gets built and financed on these terms.',
        'Talisker reports in C$; gold and AISC are in US$ (as in the PEA). FX converts the C$ market cap to US$ for the yield.',
    ],
)

# --------------------------------------------------------------------------- Endeavour
ENDEAVOUR = dict(
    code='EDV', short='Endeavour Mining', listing_short='LSE: EDV',
    key_risk='Company 1.5 Moz/yr target from 2030 (Assafou first gold H1-2029); Mana restart timing.',
    file='Endeavour_Mining_AISM_Model_2025-2033.xlsx',
    title='Endeavour Mining plc (LSE: EDV): AISM model, 2025–2033',
    subtitle="West African gold producer: Houndé, Mana (Burkina Faso); Ity, Lafigué, Assafou project (Côte d'Ivoire); Sabodala-Massawa (Senegal) · US$ unless noted · prepared Dec 11, 2026; estimates flagged in notes and cell comments",
    ccy='£', listing='LSE; pence ÷ 100', fx_label='£ per US$1',
    attributable=0.87,
    attributable_note="ESTIMATE. Host governments hold 10–20% stakes (Endeavour: Ity 85%, Houndé/Mana/Sabodala-Massawa 90%, Lafigué 80%); production-weighted ≈ 87%. Stakes are largely free-carried, so capex is modeled at 100%.",
    issue_discount=0.05, issue_discount_note='Not used in the base case (no equity issuance assumed).',
    warrant_cov=0.0, warrant_cov_note='Not used (no warrants).',
    tax_refs=[
        ("Côte d'Ivoire corporate income tax (reference)", 0.25, 'Statutory rate; mining conventions can differ.'),
        ('Burkina Faso corporate income tax (reference)', 0.275, 'Statutory rate.'),
        ('Senegal corporate income tax (reference)', 0.30, 'Statutory rate.'),
        ('Observed effective tax rate, 9M-2025 (reference)', 0.283, 'Income tax expense $303.2M on PBT $1,069.8M (9M-2025 interim). Q1-2026 implied ~40% (tax $285.0M on PBT $706.9M).'),
    ],
    tax_long_run=None,
    years=dict(
        prod=[1209000, 1110000, 1150000, 1200000, 1350000, 1500000, 1500000, 1500000, 1500000],
        aisc=[1433, 1840, 1700, 1650, 1550, 1450, 1450, 1450, 1450],
        price_2025=35.38, fx_2025=0.745,
        equity=[-63.5, -77, -77, -77, -77, -77, -77, -77, -77],
        sbc=[E, E, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8],
        tax=[0.30, 0.36, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33],
        capex=[250, 250, 550, 550, 300, 100, 100, 100, 100],
        other=[150] * 9,
        div=[350, 470, 400, 400, 400, 400, 400, 400, 400],
    ),
    notes=dict(
        prod='100% basis. 2025A: 1,209 koz (FY-2025 results). 2026E: 820 koz YTD to Q3, guided to lower half of 1,090–1,265 koz. 2027–28 ESTIMATED (Mana restart timing key; 2027 guidance due late Jan 2027). 2029: Assafou first gold H1-2029. 2030+: company 1.5 Moz/yr 2030 target held flat.',
        aisc='2025A: $1,433/oz. 2026E: YTD $1,866/oz, Q4 expected lower (guide $1,600–1,800 adj. for royalties). 2027+ ESTIMATED: lower royalties at lower gold, then Assafou (DFS AISC $1,026/oz first 8 yrs) pulls toward "first-quartile" by 2030.',
        price='2025: £35.38 (Dec 12, 2025 close, ~year-end proxy). 2026: Dec 9, 2026 close. 2027+: held flat (formula = prior year); overwrite to set your own path.',
        fx='£ per US$1. 2025: approx. year-end (GBP/USD ~1.34). 2026: GBP/USD ~1.30 (2026 low 1.2954). 2027+: held flat.',
        equity='Negative = buybacks. 2025A: $85.3M (3.4M shares). 2026E: ~$100M ($82.4M to Nov 10). 2027+ ESTIMATED ~$100M/yr (≈£77M). 2025–26 shown for cash flow; FD uses reported counts in those years.',
        sbc='ESTIMATED ~0.8M PSU/RSU vesting per year.',
        reported_fd='2025: ESTIMATED year-end count + PSUs. 2026: 241.43M shares at Nov 10, 2026 (Q3 report) + estimated PSUs/RSUs.',
        tax='ESTIMATED effective rate on AISM. 9M-2025 ETR ~28%; Q1-2026 ~40% at record gold (withholding on repatriation). 33% assumed long-run.',
        capex='ESTIMATED. Assafou upfront capital $1.2B (FID after Q3-2026; 24–30 month build; first gold H1-2029) spread 2026–29, plus ~$100M/yr other growth (Sabodala-Massawa UG, etc.). 2025 ESTIMATED.',
        other='ESTIMATED: non-sustaining exploration (~$100M 2026 budget), interest and other items outside AISC.',
        div='2025A: $350M ($1.45/sh). 2026E: H1 $230M record + H2 est. ~$240M. 2027+ ESTIMATED $400M/yr (minimum commitment ~$1.0B over 2026–28 at >$3,000/oz gold).',
    ),
    comments=dict(
        prod={'2025': 'Actual: 1,209 koz at AISC $1,433/oz (FY-2025 results, Mar 5, 2026). Q4-2025: 298 koz at $1,648/oz.',
              '2026': 'YTD-2026 to Q3: 820 koz at AISC $1,866/oz ($1,700 adj. for royalties). Company expects lower half of 1,090–1,265 koz, mainly due to Mana (underground suspended after ramp subsidence).',
              '2029': 'Assafou DFS: ~320 koz/yr first 8 years at AISC $1,026/oz; 16-yr life; 4.4 Moz P&P. FID approved after Q3-2026; first gold targeted H1-2029.',
              '2030': 'Company target: 1.5 Moz/yr by 2030 at first-quartile AISC (Assafou + Sabodala-Massawa underground). Held flat to 2033, assuming reserve replacement in line with history.'},
        price={'2025': 'Dec 12, 2025 LSE close (~3,538p). Exact Dec 31, 2025 close not found.'},
        fx={'2025': 'ESTIMATE: approx. GBP/USD 1.34 at year-end 2025.'},
    ),
    cap_asof='Latest reported (Nov 10, 2026)',
    cap=[
        ('Ordinary shares outstanding', 241.425717, None, None, None, 'Q3-2026 results: 241,425,717 shares at Nov 10, 2026; none held in treasury (buyback cancellations continue).'),
        ('PSUs / RSUs / DSUs', 2.5, None, None, None, 'ESTIMATE: share-based awards count not found in search results (see Annual Report 2025, share-based payments note).'),
    ],
    market=dict(asof='2026-12-09', asof_src='LSE close.', price=37.47,
                price_src='LSE: 3,747p on Dec 9, 2026 (prior close 3,704p).',
                fx=0.77, fx_src='GBP/USD ~1.30 in early Dec 2026 (avg 1.3008 to Dec 4; 2026 low 1.2954): £0.77 per US$1.'),
    bs_in_usd=True, bs_asof='Sep 30, 2026',
    bs=dict(cash=849, cash_src='Implied: net cash $263M + gross debt $586M (Q3-2026 results). Cash not stated directly.',
            debt=586, debt_src='Q3-2026 results: gross debt $586M (reduced by $412M). Post-quarter: $77M short-term working-capital draws (Houndé $42M, Mana $35M).'),
    ye_title='Year-end 2025 (ESTIMATED)',
    ye=[('Ordinary shares', 242.0, 'ESTIMATE: Nov 2026 count + ~1.5M 2026 buybacks − PSU vesting; FY-2025 dividend $350M ≈ $1.45/sh implies ~241M.'),
        ('PSUs / RSUs / DSUs', 2.5, 'ESTIMATE.')],
    facts=[
        ('FY-2025 production & AISC', '1,209 koz at $1,433/oz (Q4: 298 koz at $1,648/oz)', 'FY-2025 results, Mar 5, 2026', 'https://www.globenewswire.com/news-release/2026/03/05/3249856/0/en/Endeavour-Reports-Strong-FY-2025-Results.html'),
        ('FY-2026 guidance', '1,090–1,265 koz at AISC $1,600–1,800/oz', 'FY-2025 results, Mar 5, 2026', 'https://www.endeavourmining.com/news-and-media/news/endeavour-reports-strong-fy-2025-results/'),
        ('YTD-2026 (to Q3)', '820 koz at $1,866/oz ($1,700 royalty-adjusted); lower half of production guidance; Mana below guidance', 'Q3-2026 results, Nov 12, 2026', 'https://www.globenewswire.com/news-release/2026/11/12/3401245/0/en/endeavour-reports-strong-q3-2026-results.html'),
        ('Assafou', 'DFS: ~320 koz/yr first 8 yrs at AISC $1,026/oz; 16-yr life; 4.4 Moz P&P; upfront capex $1.2B; FID approved; first gold H1-2029', 'Assafou DFS release; Q3-2026 results/call', 'https://www.endeavourmining.com/news-and-media/news/endeavour-announces-positive-dfs-results-assafou-project-underpins-next-phase-organic-growth/'),
        ('2030 target', '1.5 Moz/yr by 2030 at first-quartile AISC', 'Q3-2026 slides / Assafou DFS', 'https://ng.investing.com/news/stock-market-news/endeavour-mining-q3-2026-slides-record-cash-flow-mana-weighs-93CH-2803510'),
        ('Shareholder returns 2025', '$435.3M: $350M dividends ($1.45/sh) + $85.3M buybacks (3.4M shares); FCF $1,156M; net debt ~$157M at YE', 'FY-2025 results coverage (Engineering News)', 'https://engineeringnews.co.za/article/endeavour-declares-record-half-year-dividend-as-free-cash-flow-tops-1bn-2026-01-29'),
        ('Shareholder returns 2026', 'H1 dividend $230M (~$0.95/sh); buybacks $82.4M to Nov 10; 2026–28 minimum dividend ~$1.0B', 'H1/Q3-2026 results', 'https://www.nasdaq.com/press-release/endeavour-reports-strong-h1-2026-results-2026-07-30'),
        ('Shares & balance sheet', '241,425,717 shares (Nov 10, 2026); net cash $263M, gross debt $586M (Sep 30, 2026)', 'Q3-2026 results', 'https://www.globenewswire.com/news-release/2026/11/12/3401245/0/en/endeavour-reports-strong-q3-2026-results.html'),
        ('Share price', '3,747p (Dec 9, 2026); ~3,538p (Dec 12, 2025)', 'LSE quote pages', 'https://www.lse.co.uk/SharePrice.html?shareprice=EDV&share=Endeavour-Mining'),
        ('GBP/USD', 'Dec 2026 avg 1.3008 to Dec 4; 2026 low 1.2954', 'Pound Sterling Live', 'https://www.poundsterlinglive.com/data/currencies/gbp-pairs/GBPUSD-exchange-rate/history/2026'),
    ],
    method_notes=[
        'Production and AISC are on a 100% basis (as Endeavour reports); AISM is scaled by the attributable share lever (C6 on the model sheet) so the yield compares like-for-like with the equity market cap.',
        'Endeavour reports in US$ and its primary listing is in London, quoted in pence; the model uses pounds (pence ÷ 100) and £ per US$1.',
        'Buybacks are modeled at the held-flat share price; dividends are a memo item and do not change the share count.',
    ],
)

# --------------------------------------------------------------------------- Aris
ARIS = dict(
    code='ARIS', short='Aris Mining', listing_short='TSX: ARIS',
    key_risk='~500 koz/yr target from 2028 (Segovia + Marmato expansions); Toroparu/Soto Norte excluded.',
    file='Aris_Mining_AISM_Model_2025-2033.xlsx',
    title='Aris Mining Corporation (TSX: ARIS): AISM model, 2025–2033',
    subtitle='Colombian gold producer: Segovia and Marmato (bulk-mining expansion); Soto Norte and Toroparu (Guyana) projects not in model · US$ unless noted · prepared Dec 11, 2026; estimates flagged in notes and cell comments',
    ccy='C$', listing='TSX', fx_label='C$ per US$1',
    attributable=1.0, attributable_note='Segovia and Marmato modeled at 100% (verify ownership in latest AIF).',
    issue_discount=0.05, issue_discount_note='Not used in the base case (no equity issuance assumed).',
    warrant_cov=0.0, warrant_cov_note='Not used.',
    tax_refs=[('Colombia corporate income tax (reference)', 0.35, 'Statutory rate.')],
    tax_long_run=None,
    years=dict(
        prod=[256503, 300000, 420000, 500000, 500000, 500000, 500000, 500000, 500000],
        aisc=[1705, 2050, 1850, 1600, 1550, 1550, 1550, 1550, 1550],
        price_2025=22.26, fx_2025=1.37,
        equity=[0, 0, 0, 0, 0, 0, 0, 0, 0],
        sbc=[E, E, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
        tax=[0.38] * 9,
        capex=[230, 400, 150, 60, 50, 50, 50, 50, 50],
        other=[80] * 9,
        div=[0] * 9,
    ),
    notes=dict(
        prod='2025A: 256,503 oz (Segovia 227,762; Marmato 28,741). 2026E: 217.3 koz YTD to Q3, on track for low end of 300–350 koz. 2027 ESTIMATED: Segovia nameplate + Marmato CIP ramp. 2028+: company ~500 koz/yr target held flat (Toroparu/Soto Norte excluded).',
        aisc='Total AISC (owner mining + contract mining partners). 2025A: $1,705/oz. 2026E: YTD $2,039/oz. 2027+ ESTIMATED: lower gold cuts gold-linked CMP ore costs and royalties; Marmato bulk mining lowers the blend.',
        price='2025: C$22.26 (Dec 31, 2025 close per Motley Fool YTD base). 2026: Dec 10, 2026 estimate (see Cap Structure). 2027+: held flat; overwrite to set your own path.',
        fx='2025: approx. year-end USD/CAD. 2026: current. 2027+: held flat.',
        equity='No equity issuance or buybacks assumed. 2025 warrant/option exercise proceeds not captured.',
        sbc='ESTIMATED net +1.0M options per year (grants less exercises/forfeits; FD was ~flat from YE2025 to Oct 2026).',
        reported_fd='2025: YE2025 shares (tracker) + 4.79M options (40-F). 2026: company-reported FD 210.5M (Oct 2, 2026).',
        tax='ESTIMATE: Colombia 35% statutory plus non-deductible items; ~38% effective.',
        capex='ESTIMATED. 2026: Marmato CIP/bulk mine (~$118M left to first gold at Jul 1) + Segovia expansion ($21M growth in Q3). Tapers after the 2027 ramp. Toroparu/Soto Norte capex excluded.',
        other='ESTIMATED: exploration, corporate and interest on ~$500M of debt (2029 senior notes, gold notes).',
        div='No dividend assumed.',
    ),
    comments=dict(
        prod={'2025': 'Actual: 256,503 oz (+22% y/y), above guidance mid-point (Jan 2026 release; Q4-2025 results).',
              '2026': 'YTD to Q3-2026: 217.3 koz (Segovia 194.4 koz; Marmato 22.9 koz). Q4 Segovia expected 70–75 koz; Marmato CIP first gold targeted Dec 2026.',
              '2028': 'Company target: ~500 koz/yr once Segovia and Marmato expansions are fully ramped (nameplate targeted 2027). Toroparu and Soto Norte could add ~500 koz/yr longer term (not modeled).'},
        aisc={'2025': 'Total AISC $1,705/oz; owner-mining AISC $1,534/oz; CMP sales margin 44%.',
              '2026': 'Combined YTD-2026 AISC $2,039/oz at ~$4,400 gold. Guidance assumes $4,400 gold, COP 3,800.'},
        price={'2026': 'TSX close for Dec 10 not found; NYSE ARIS ~US$13.92 on Dec 10, 2026 × 1.42 = C$19.77. TSX close Dec 3: C$20.85.'},
    ),
    cap_asof='Company-reported (Oct 2, 2026)',
    cap=[
        ('Common shares outstanding', 206.6, None, None, None, 'Aris capital structure page: 206.6M issued & outstanding at Oct 2, 2026.'),
        ('Stock options & other dilutive', 3.9, None, None, None, 'Company FD 210.5M less basic. Strikes not found: treated as zero-strike in the treasury-method line (upper bound).'),
    ],
    cap_excluded_note='6.0M shares issuable to Mubadala only on receipt of the Soto Norte environmental licence (contingent; excluded from FD).',
    market=dict(asof='2026-12-10', asof_src='Estimate from NYSE trade.', price=19.77,
                price_src='TSX close for Dec 10 not found. NYSE ARIS last ~US$13.92 on Dec 10, 2026 (MarketBeat, −7% intraday) × 1.42 = C$19.77. TSX close Dec 3, 2026: C$20.85.',
                fx=1.42, fx_src='Approx. USD/CAD, Q4 2026.'),
    bs_in_usd=True, bs_asof='Sep 30, 2026',
    bs=dict(cash=419, cash_src='Q3-2026 results: cash $419M at Sep 30, 2026.',
            debt=500.9, debt_src='Q3-2026 financial statements: 2029 senior notes ~$458M + gold notes ~$43M. Wheaton Marmato stream ($175M fully funded) not included.'),
    ye_title='Year-end 2025',
    ye=[('Common shares', 205.5, 'Third-party tracker (tickerstat) YE2025; Q4-2025 MD&A cites 206.3M at MD&A date.'),
        ('Stock options', 4.785908, '40-F option rollforward: 4,785,908 outstanding at Dec 31, 2025.')],
    facts=[
        ('2025 production', '256,503 oz (Segovia 227,762; Marmato 28,741), +22% y/y', 'Aris 2025 production & 2026 guidance release, Jan 2026', 'https://www.prnewswire.com/news-releases/aris-mining-delivers-strong-2025-gold-production-above-guidance-mid-point-and-outlines-accelerating-growth-into-2026-302667215.html'),
        ('2025 AISC', 'Total AISC $1,705/oz; owner-mining AISC $1,534/oz; CMP margin 44%', 'Q4 & FY2025 results', 'https://wp-arismining-2023.s3.ca-central-1.amazonaws.com/media/2026/03/Aris-Mining-Reports-Q4-and-Full-Year-2025-Results.pdf'),
        ('2026 guidance', '300–350 koz; owner-mining AISC $1,700–1,800/oz at $4,400 gold, COP 3,800', 'Jan 2026 release / MD&A', 'https://wp-arismining-2023.s3.ca-central-1.amazonaws.com/media/2026/01/Aris-Mining-2025-Gold-Production-and-2026-Guidance-vF-1.pdf'),
        ('YTD-2026 (to Q3)', '217.3 koz (+16%); combined AISC $2,039/oz; low end of guidance; cash $419M', 'Q3-2026 production & results', 'https://www.nasdaq.com/press-release/aris-mining-reports-q3-2026-results-2026-11-04'),
        ('Growth target', '~500 koz/yr once Segovia & Marmato expansions ramp (nameplate 2027); Toroparu & Soto Norte could add ~500 koz/yr', 'Q3-2026 results / call', 'https://www.benzinga.com/news/26/11/62898090/aris-mining-q3-2026-earnings-call-transcript'),
        ('Debt', '~$500.9M at Sep 30, 2026 (2029 senior notes, gold notes)', 'Q3-2026 financial statements (6-K)', 'https://www.sec.gov/Archives/edgar/data/0001964504/000196450426000035/arismining-financialsq32026.htm'),
        ('Capital structure', '206.6M shares; 210.5M FD (Oct 2, 2026); 6M contingent Mubadala shares', 'Aris capital structure page; Q1-2026 MD&A', 'https://www.aris-mining.com/investors/capital-structure/capital'),
        ('Share price', 'C$22.26 (Dec 31, 2025); C$20.85 (Dec 3, 2026); NYSE ~US$13.92 (Dec 10, 2026)', 'Motley Fool; 6ix.com; MarketBeat', 'https://www.marketbeat.com/instant-alerts/price-aris-mining-nyse-aris-stock-falls-7-heres-why-2026-12-10/'),
    ],
    method_notes=[
        'Segovia buys ore from contract mining partners (CMPs) at gold-linked prices, so Aris\'s AISC moves strongly with gold; the fixed-AISC assumption overstates bear-case margin compression and bull-case expansion.',
        'The Wheaton precious-metals stream on Marmato reduces realized revenue on a share of Marmato output; not modeled separately.',
        'Toroparu (PFS in progress, construction decision expected early 2027) and Soto Norte (licensing) are upside not included in production, capex or share count.',
    ],
)

# --------------------------------------------------------------------------- Mineros
MINEROS = dict(
    code='MSA', short='Mineros', listing_short='TSX: MSA',
    key_risk='Porvenir expansion from 2029; La Pepa / Tolima (500 koz GEO target) excluded.',
    file='Mineros_AISM_Model_2025-2033.xlsx',
    title='Mineros S.A. (TSX: MSA; BVC: MINEROS): AISM model, 2025–2033',
    subtitle='Gold producer: Hemco (Nicaragua) and Nechí alluvial (Colombia); Porvenir expansion from 2029; La Pepa (Chile) and Tolima not in model · US$ unless noted · prepared Dec 11, 2026; estimates flagged in notes and cell comments',
    ccy='C$', listing='TSX', fx_label='C$ per US$1',
    attributable=1.0, attributable_note='Hemco and Nechí modeled at 100% (verify ownership in latest AIF).',
    issue_discount=0.05, issue_discount_note='Not used in the base case (no equity issuance assumed).',
    warrant_cov=0.0, warrant_cov_note='Not used.',
    tax_refs=[
        ('Colombia corporate income tax (reference)', 0.35, 'Statutory rate (Nechí).'),
        ('Nicaragua income tax (reference)', 0.30, 'Statutory rate (Hemco).'),
        ('Observed effective tax rate, FY2025 (reference)', 0.374, 'Income tax $86.5M on pretax income $231.5M (FY2025, data aggregator).'),
    ],
    tax_long_run=None,
    years=dict(
        prod=[221608, 240000, 255000, 265000, 295000, 330000, 330000, 330000, 330000],
        aisc=[2032, 2330, 2150, 2100, 2050, 2000, 2000, 2000, 2000],
        price_2025=5.50, fx_2025=1.37,
        equity=[-16.4, -38, -38, -38, 0, 0, 0, 0, 0],
        sbc=[E, E, 0, 0, 0, 0, 0, 0, 0],
        tax=[0.37, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35],
        capex=[60, 113, 130, 150, 60, 40, 40, 40, 40],
        other=[35] * 9,
        div=[30, 88, 40, 40, 40, 40, 40, 40, 40],
    ),
    notes=dict(
        prod='2025A: 221,608 oz. 2026E: ~180 koz YTD to Q3; guidance raised twice to 235–245 koz. 2027–28 ESTIMATED: Hemco plant to ~2,500 tpd + debottlenecking. 2029–30: Porvenir (construction decision early 2027) adds 55–72 koz GEO/yr. La Pepa/Tolima (500 koz 2030 target) excluded.',
        aisc='AISC per oz sold. 2025A: $2,032/oz. 2026E: 9M $2,310/oz (below guidance $2,370–2,470). 2027+ ESTIMATED: Hemco buys artisanal ore at gold-linked prices, so AISC falls with the lower gold deck.',
        price='2025: ~C$5.50 (ESTIMATE; ~C$5.48 implied Jan 2, 2026; C$5.65 Dec 15, 2025). 2026: Dec 8, 2026 close. 2027+: held flat; overwrite to set your own path.',
        fx='2025: approx. year-end USD/CAD. 2026: current. 2027+: held flat.',
        equity='Negative = buybacks. 2025A: ~$12M (≈C$16.4M). 2026–28: US$80M three-year program approved Mar 2026 (≈US$27M/yr ≈ C$38M/yr, ESTIMATED pacing). 2025–26 shown for cash flow; FD uses reported counts.',
        sbc='No material share-based dilution identified.',
        reported_fd='2025: ESTIMATE (~296M; $29.6M dividend at $0.10/sh). 2026: 296.4M (6ix.com, Dec 2026). No options/warrants identified.',
        tax='ESTIMATE: FY2025 observed ~37%; 35% assumed thereafter (Colombia 35% / Nicaragua 30% blend plus non-deductibles).',
        capex='ESTIMATED. 2026: >$113M committed to expansion (Hemco plant, Porvenir engineering). 2027–29: Porvenir build (capex not found; ESTIMATE).',
        other='ESTIMATED: exploration (La Pepa PEA, Tolima, near-mine) and corporate items outside AISC.',
        div='2025A: $0.10/sh ≈ $29.6M. 2026E: $29.6M normal + $58M special ($0.20/sh, paid Dec 4, 2026). 2027+ ESTIMATED ~$40M/yr.',
    ),
    comments=dict(
        prod={'2025': 'Actual: 221,608 oz (+4% y/y); Nechí +9% on recoveries/throughput (FY2025 results, Feb 2026).',
              '2026': 'Guidance raised to 235–245 koz (Hemco 148–152 koz; Nechí 87–93 koz) with Q3 results; ~75% of mid-point produced by end-Sep.',
              '2029': 'Porvenir: major permits received, detailed engineering underway; construction decision expected early 2027; adds 55–72 koz GEO/yr. Timing ESTIMATED.'},
        aisc={'2025': 'FY2025 AISC per oz sold $2,032; cash cost $1,746.',
              '2026': '9M-2026 AISC $2,310/oz; Q3 realized gold ~$4,300/oz.'},
        price={'2025': 'ESTIMATE: Dec 31, 2025 close not found.'},
    ),
    cap_asof='Latest reported (Dec 2026)',
    cap=[('Common shares outstanding', 296.4, None, None, None, '6ix.com: 296.4M shares (Dec 2026); Motley Fool 295.78M. No options, warrants or convertibles identified.')],
    market=dict(asof='2026-12-08', asof_src='TSX close.', price=7.37,
                price_src='6ix.com: C$7.37 close Dec 8, 2026 (−2.0%). Nov 10, 2026: C$9.32. Special dividend of US$0.20 paid Dec 4.',
                fx=1.42, fx_src='Approx. USD/CAD, Q4 2026.'),
    bs_in_usd=True, bs_asof='Sep 30, 2026',
    bs=dict(cash=54.0, cash_src='Q3-2026: cash & equivalents $54.0M; plus $224.5M precious-metals inventory and $71.3M gold-backed receivables (not included). Oct 2026 gold sale: $73.2M.',
            debt=None, debt_src='Total debt not found in search results; a Q3-2026 recap cites net cash of $71.7M (definition unclear). Verify in Q3-2026 MD&A.'),
    ye_title='Year-end 2025 (ESTIMATED)',
    ye=[('Common shares', 296.0, 'ESTIMATE: FY2025 dividend $29.6M at $0.10/sh implies ~296M.')],
    facts=[
        ('FY2025 production & costs', '221,608 oz (+4%); AISC $2,032/oz sold; cash cost $1,746/oz; revenue ~$800M; $42M returned', 'Q4 & FY2025 results, Feb 2026', 'https://www.businesswire.com/news/home/20260218748240/en/Mineros-Reports-Fourth-Quarter-and-Full-Year-2025-Results-Record-Annual-Revenue-of-%24800-Million-Net-Profit-and-Free-Cash-Flow-Production-Guidance-Exceeded-%2442-Million-Returned-to-Investors-2026-Growth-Strategy-Announced'),
        ('2026 guidance', 'Original 213–233 koz at AISC $2,370–2,470/oz; raised to 220–240 koz (H1) then 235–245 koz (Q3)', '2026 guidance (Feb 2026); Q3-2026 production release', 'https://www.globenewswire.com/news-release/2026/10/13/3379694/0/en/mineros-reports-strong-q3-2026-gold-production-of-62-565-ounces-raises-full-year-guidance-to-235-000-245-000-ounces.html'),
        ('9M-2026', '~180 koz (+11%); AISC $2,310/oz; Q3 realized ~$4,300/oz; special dividend $0.20/sh (~$58M)', 'Q3-2026 results / call, Nov 11, 2026', 'https://www.benzinga.com/news/26/11/63194994/mineros-q3-2026-earnings-call-transcript'),
        ('Growth pipeline', 'Hemco to ~2,500 tpd by end-2026; Porvenir decision early 2027 (+55–72 koz GEO/yr); La Pepa PEA H1-2027; 500 koz GEO 2030 target', 'Q3-2026 call; Crux Investor', 'https://www.cruxinvestor.com/posts/mineros-raised-guidance-twice-4-milestones-by-mid-2027-test-its-team'),
        ('Shareholder returns', 'FY2025: $30M dividends + ~$12M buybacks; 2026: $0.10/sh dividend + US$80M 3-yr buyback approved', 'Results of 2026 shareholder meeting', 'https://www.businesswire.com/news/home/20260330285180/en/Mineros-Announces-Results-of-2026-Shareholder-Meeting'),
        ('Share price & count', 'C$7.37 (Dec 8, 2026); 296.4M shares', '6ix.com', 'https://6ix.com/stock/otc-mnsaf/mineros-sa'),
    ],
    method_notes=[
        'Hemco sources a large share of feed from artisanal miners at gold-linked prices, so Mineros\'s AISC moves strongly with gold; the fixed-AISC assumption overstates bear-case margin compression and bull-case expansion.',
        'Production is gold ounces; Mineros also reports gold-equivalent ounces (silver by-product), and its 500 koz 2030 target is in GEO.',
    ],
)

COMPANIES = [TALISKER, ENDEAVOUR, ARIS, MINEROS]

COMBINED_FILE = 'Gold_Miners_AISM_Comparison_2025-2033.xlsx'
COMBINED_ORDER = [ENDEAVOUR, ARIS, MINEROS, TALISKER]

if __name__ == '__main__':
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for cfg in COMPANIES:
        path = os.path.join(out_dir, cfg['file'])
        build(cfg, path)
        print('saved', path)
    path = os.path.join(out_dir, COMBINED_FILE)
    build_combined(
        COMBINED_ORDER, path,
        title='Gold miners AISM comparison, 2025–2033: Endeavour, Aris, Mineros, Talisker',
        subtitle='US$ unless noted · all four full models in this workbook, linked live · prepared Dec 11, 2026 from company releases and filings; estimates flagged on each company\'s sheets',
    )
    print('saved', path)
