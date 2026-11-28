import { AlertTriangle, CheckCircle2, Lock, RefreshCw, ShieldAlert } from 'lucide-react';
import { useState } from 'react';
import type { DeskQuotePrivate } from '../types';

interface DeskPrivatePanelProps {
  quote: DeskQuotePrivate | null;
  onQuickFixRate: (skuId: number, newCost: number) => Promise<void>;
  onOverrideUnlock: (note: string) => Promise<void>;
  isBusy: boolean;
}

const inr = (v: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(v);

export function DeskPrivatePanel({ quote, onQuickFixRate, onOverrideUnlock, isBusy }: DeskPrivatePanelProps) {
  const [customCosts, setCustomCosts] = useState<Record<number, string>>({});
  const [overrideNote, setOverrideNote] = useState('Approved by Sales Coordinator after morning mill check');

  if (!quote) {
    return (
      <section className="card-surface">
        <div className="section-title">Sales Desk Private Cost &amp; Margin Vault</div>
        <p className="section-desc">
          Evaluate any Hinglish RFQ or click one of the 3 bundled WAV clips above to inspect private factory purchase
          rates, AST mass bundling, corridor freight, and AMBER_MARGIN_GUARD status.
        </p>
      </section>
    );
  }

  const isLocked = quote.guard_status === 'AMBER_LOCKED' && !quote.override_approved;

  return (
    <section className="stack-col" aria-label="Sales Desk Private View">
      <div className={`guard-banner ${isLocked ? '' : 'is-green'}`} role="region" aria-live="polite">
        <div className="guard-title">
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
            {isLocked ? <AlertTriangle size={18} /> : <CheckCircle2 size={18} />}
            <span>
              {isLocked
                ? 'AMBER_MARGIN_GUARD ACTIVE — Buyer Dispatch Locked (HTTP 409)'
                : quote.override_approved
                  ? 'GREEN_READY via Coordinator Override — Safe to Dispatch'
                  : 'GREEN_READY — Fresh Rates & Margin Above Floor'}
            </span>
          </span>
          <span className="tabular" style={{ fontSize: 12.5 }}>
            {quote.parse_latency_ms} ms parse
          </span>
        </div>

        {quote.guard_reasons.length > 0 && (
          <ul className="guard-reasons">
            {quote.guard_reasons.map((r) => {
              const matchingLine = quote.lines.find((l) => l.sku_code === r.sku_code);
              return (
                <li key={`${r.code}-${r.sku_code}`} className="guard-reason-item">
                  <span>
                    <strong>{r.code}</strong> ({r.sku_code}): {r.detail}
                  </span>
                  {r.code === 'STALE_COMMODITY_RATE' && matchingLine && (
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                      <input
                        aria-label={`Updated factory cost for ${matchingLine.sku_code}`}
                        type="number"
                        step="1"
                        className="field-input tabular"
                        style={{ width: 96, minHeight: 34, padding: '4px 8px' }}
                        value={customCosts[matchingLine.sku_id] ?? String(matchingLine.factory_cost_inr)}
                        onChange={(e) =>
                          setCustomCosts((prev) => ({ ...prev, [matchingLine.sku_id]: e.target.value }))
                        }
                      />
                      <button
                        type="button"
                        className="btn btn-amber"
                        style={{ minHeight: 34, padding: '0 12px', fontSize: 12.5 }}
                        disabled={isBusy}
                        onClick={() => {
                          const raw = Number(customCosts[matchingLine.sku_id] ?? matchingLine.factory_cost_inr);
                          if (raw > 0) void onQuickFixRate(matchingLine.sku_id, raw);
                        }}
                      >
                        <RefreshCw size={13} />
                        <span>Refresh Rate &amp; Re-Eval</span>
                      </button>
                    </span>
                  )}
                </li>
              );
            })}
          </ul>
        )}

        {isLocked && (
          <div className="inline-fix-row">
            <input
              aria-label="Override justification note"
              className="field-input"
              style={{ flex: 1, minHeight: 38 }}
              value={overrideNote}
              onChange={(e) => setOverrideNote(e.target.value)}
            />
            <button
              type="button"
              className="btn btn-outline"
              style={{ minHeight: 38, fontSize: 13 }}
              disabled={isBusy || overrideNote.trim().length < 5}
              onClick={() => void onOverrideUnlock(overrideNote)}
            >
              <ShieldAlert size={15} />
              <span>Supervisor Override Lock</span>
            </button>
          </div>
        )}
      </div>

      <div className="card-surface">
        <div className="section-header">
          <div>
            <h2 className="section-title">Desk Private Breakdown</h2>
            <p className="section-desc">
              Freight Tier: {quote.freight_tier} · Est. Profit: <strong className="tabular">{inr(quote.total_profit_inr)}</strong> (
              <strong className="tabular">{quote.blended_margin_pct.toFixed(1)}%</strong> blended)
            </p>
          </div>
          <span className="tag-chip is-danger">
            <Lock size={12} />
            <span>PRIVATE TO SALES DESK ONLY</span>
          </span>
        </div>

        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Item &amp; Mill Vendor</th>
                <th className="num">Eff. Qty / Mass</th>
                <th className="num">Factory Cost</th>
                <th className="num">Rate Age</th>
                <th className="num">Buyer Unit Rate</th>
                <th className="num">Pre-GST Margin</th>
              </tr>
            </thead>
            <tbody>
              {quote.lines.map((ln) => {
                const marginLow = ln.margin_pct < ln.floor_margin_pct;
                const stale = ln.rate_age_days > 7;
                return (
                  <tr key={ln.sku_code}>
                    <td>
                      <div style={{ fontWeight: 700 }}>{ln.name}</div>
                      <div className="section-desc">
                        {ln.sku_code} · Supplier: <strong>{ln.supplier_vendor}</strong>
                      </div>
                      {ln.std_lengths_count !== null && (
                        <div className="section-desc">
                          {ln.kg_per_meter} kg/m basis · {ln.std_lengths_count} std pack units
                        </div>
                      )}
                    </td>
                    <td className="num tabular">
                      {ln.requested_qty.toLocaleString('en-IN')} {ln.requested_unit}
                      {ln.requested_unit !== 'kg' && (
                        <div className="section-desc">{ln.effective_weight_kg.toLocaleString('en-IN')} kg</div>
                      )}
                    </td>
                    <td className="num tabular">{inr(ln.factory_cost_inr)}</td>
                    <td className="num">
                      <span className={`tag-chip ${stale ? 'is-warn' : 'is-ok'}`}>
                        {ln.rate_age_days}d {stale ? 'STALE' : 'FRESH'}
                      </span>
                    </td>
                    <td className="num tabular">
                      {inr(ln.applied_unit_price_inr)}
                      <div className="section-desc">Taxable {inr(ln.taxable_unit_price_inr)}</div>
                    </td>
                    <td className="num">
                      <span className={`tag-chip ${marginLow ? 'is-danger' : 'is-ok'} tabular`}>
                        {ln.margin_pct.toFixed(1)}% / floor {ln.floor_margin_pct.toFixed(0)}%
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
