import { useMemo, useState } from 'react';
import { companies } from './data/companies';
import { defaultGoldPriceDeck } from './data/goldPrice';
import { runValuation, withCapitalMarkets } from './lib/valuation';
import type { CompanyInputs, GoldPriceScenarioName, GoldPriceYear } from './types';
import { CompanySelector } from './components/CompanySelector';
import { SummaryCards } from './components/SummaryCards';
import { GoldPricePanel } from './components/GoldPricePanel';
import { AssumptionsPanel } from './components/AssumptionsPanel';
import { ProjectionsPanel } from './components/ProjectionsPanel';
import { ReserveResourcePanel } from './components/ReserveResourcePanel';
import { FcfCharts } from './components/FcfCharts';
import { FcfTable } from './components/FcfTable';
import { AismPanel } from './components/AismPanel';

function cloneCompany(c: CompanyInputs): CompanyInputs {
  return JSON.parse(JSON.stringify(c));
}

function buildInitialState(): Record<string, CompanyInputs> {
  return Object.fromEntries(companies.map((c) => [c.id, withCapitalMarkets(cloneCompany(c))]));
}

function App() {
  const [companyState, setCompanyState] = useState<Record<string, CompanyInputs>>(buildInitialState);
  const [selectedId, setSelectedId] = useState(companies[0].id);
  const [goldPrices, setGoldPrices] = useState<GoldPriceYear[]>(() =>
    JSON.parse(JSON.stringify(defaultGoldPriceDeck)),
  );
  const [scenario, setScenario] = useState<GoldPriceScenarioName>('base');

  const inputs = companyState[selectedId];

  const result = useMemo(() => runValuation(inputs, goldPrices), [inputs, goldPrices]);

  function updateInputs(next: CompanyInputs) {
    setCompanyState((prev) => ({ ...prev, [selectedId]: next }));
  }

  function resetAll() {
    setCompanyState(buildInitialState());
    setGoldPrices(JSON.parse(JSON.stringify(defaultGoldPriceDeck)));
  }

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100">
      <header className="border-b border-neutral-800 bg-neutral-950/95 px-4 py-4 sm:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h1 className="text-lg font-semibold tracking-tight text-neutral-50">
                Gold Miners Valuation Tool
              </h1>
              <p className="text-xs text-neutral-500">
                Fully diluted shares · gold price & AISC projections · AISM & AISM yield ·
                reserve/resource life · FCF yield, FCF/share & buyback modeling
              </p>
            </div>
            <CompanySelector
              companies={companies}
              selectedId={selectedId}
              onSelect={setSelectedId}
              onReset={resetAll}
            />
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-8">
        <div className="rounded-lg border border-amber-900/50 bg-amber-950/30 px-4 py-2.5 text-xs text-amber-200">
          Talisker (TSK) inputs were compiled from company releases and filings as of Dec 2026, with
          estimates flagged in <code>src/data/companies/talisker.ts</code>. The other companies are
          illustrative placeholders. Verify everything against the latest 10-K/40-F/AIF, MD&A and
          technical reports (in <code>src/data/companies/</code>, or via the editable fields below)
          before using this for real investment decisions.
        </div>

        <SummaryCards result={result} />

        <AismPanel
          inputs={inputs}
          onChange={updateInputs}
          rows={result.aism[scenario]}
          scenario={scenario}
          onScenarioChange={setScenario}
        />

        <FcfCharts result={result} />

        <FcfTable scenario={scenario} onScenarioChange={setScenario} rows={result.years[scenario]} />

        <ReserveResourcePanel
          inputs={inputs}
          onChange={updateInputs}
          reserveLifeYears={result.reserveLifeYears}
          resourceLifeYears={result.resourceLifeYears}
        />

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <AssumptionsPanel inputs={inputs} onChange={updateInputs} />
          <GoldPricePanel goldPrices={goldPrices} onChange={setGoldPrices} />
        </div>

        <ProjectionsPanel inputs={inputs} onChange={updateInputs} />

        <div className="rounded-lg border border-neutral-800 bg-neutral-900/40 px-4 py-3 text-xs leading-relaxed text-neutral-500">
          <p className="font-medium text-neutral-400">Notes</p>
          <p className="mt-1">{inputs.notes}</p>
        </div>
      </main>

      <footer className="border-t border-neutral-800 px-4 py-6 text-center text-xs text-neutral-600 sm:px-8">
        For research and educational purposes only. Not investment advice.
      </footer>
    </div>
  );
}

export default App;
