import { AlertTriangle, CheckCircle2, ChevronDown, ChevronUp, Lock, RefreshCw } from 'lucide-react';
import { useState } from 'react';
import type { DeskQuotePrivate, GuardReason } from '../types';

interface DeskPrivatePanelProps {
  quote: DeskQuotePrivate | null;
  onQuickFixRate: (skuId: number, newCost: number) => Promise<void>;
  onOverrideUnlock: (note: string) => Promise<void>;
  isBusy: boolean;
}

const inr = (v: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(v);

function friendlyReason(r: GuardReason, itemName?: string): string {
  const label = itemName || r.sku_code;
  if (r.code === 'STALE_COMMODITY_RATE') {
    return `${label}: factory cost rate is older than 7 days — confirm today's price.`;
  }
  if (r.code === 'BELOW_MOQ') {
    return `${label}: ${r.detail.replace('MOQ', 'minimum order')}.`;
  }
  return `${label}: profit margin dropped below your safe floor.`;
}

export function DeskPrivatePanel({ quote, onQuickFixRate, onOverrideUnlock, isBusy }: DeskPrivatePanelProps) {
  const [customCosts, setCustomCosts] = useState<Record<number, string>>({});
  const [showCostDetails, setShowCostDetails] = useState(false);

  if (!quote) {
    return null;
  }

  const isLocked = quote.guard_status === 'AMBER_LOCKED' && !quote.override_approved;

  return (
    <section className="stack-col" aria-label="Your Private Cost & Profit">
      {isLocked ? (
        <div className="guard-banner" role="region" aria-live="polite">
          <div className="guard-title">
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
              <AlertTriangle size={18} />
              <span>Rate Check Needed Before Sending</span>
            </span>
          </div>

          <ul className="guard-reasons">
            {quote.guard_reasons.map((r) => {
              const line = quote.lines.find((l) => l.sku_code === r.sku_code);
              return (
                <li key={`${r.code}-${r.sku_code}`} className="guard-reason-item">
                  <span>{friendlyReason(r, line?.name)}</span>
                  {r.code === 'STALE_COMMODITY_RATE' && line && (
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                      <input
                        aria-label={`Today's cost for ${line.sku_code}`}
                        type="number"
                        step="1"
                        className="field-input tabular"
                        style={{ width: 88, minHeight: 34, padding: '4px 8px' }}
                        value={customCosts[line.sku_id] ?? String(line.factory_cost_inr)}
                        onChange={(e) =>
                          setCustomCosts((prev) => ({ ...prev, [line.sku_id]: e.target.value }))
                        }
                      />
                      <button
                        type="button"
                        className="btn btn-amber"
                        style={{ minHeight: 34, padding: '0 14px', fontSize: 13 }}
                        disabled={isBusy}
                        onClick={() => {
                          const raw = Number(customCosts[line.sku_id] ?? line.factory_cost_inr);
                          if (raw > 0) void onQuickFixRate(line.sku_id, raw);
                        }}
                      >
                        <RefreshCw size={13} />
                        <span>Update &amp; Unlock</span>
                      </button>
                    </span>
                  )}
                </li>
              );
            })}
          </ul>

          <div className="inline-fix-row">
            <button
              type="button"
              className="btn btn-outline"
              style={{ minHeight: 34, padding: '0 14px', fontSize: 12.5 }}
              disabled={isBusy}
              onClick={() => void onOverrideUnlock('Approved by owner')}
            >
              Send Anyway
            </button>
          </div>
        </div>
      ) : (
        <div className="safe-strip" role="region" aria-live="polite">
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 700, fontSize: 14 }}>
            <CheckCircle2 size={17} />
            <span>
              Your Profit: <strong className="tabular">{inr(quote.total_profit_inr)}</strong> ({quote.blended_margin_pct.toFixed(1)}%)
            </span>
          </div>

          <button
            type="button"
            className="btn btn-outline"
            style={{ minHeight: 34, padding: '0 12px', fontSize: 12.5 }}
            onClick={() => setShowCostDetails((v) => !v)}
          >
            <Lock size={12} />
            <span>My Cost</span>
            {showCostDetails ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
        </div>
      )}

      {(isLocked || showCostDetails) && (
        <div className="card-surface">
          <div className="section-header" style={{ marginBottom: 8 }}>
            <span style={{ fontWeight: 700, fontSize: 14 }}>Private Cost Breakdown (Hidden from Customer)</span>
            <span className="section-desc tabular">
              Profit {inr(quote.total_profit_inr)} ({quote.blended_margin_pct.toFixed(1)}%)
            </span>
          </div>
          <div className="receipt-list">
            {quote.lines.map((ln) => (
              <div key={ln.sku_code} className="receipt-item" style={{ padding: '10px 12px' }}>
                <div>
                  <div style={{ fontWeight: 600, fontSize: 13.5 }}>{ln.name}</div>
                  <div className="section-desc">
                    Supplier: {ln.supplier_vendor} · Updated {ln.rate_age_days}d ago
                  </div>
                </div>
                <div style={{ textAlign: 'right' }} className="tabular">
                  <div style={{ fontWeight: 700, fontSize: 13.5 }}>Cost {inr(ln.factory_cost_inr)}/{ln.unit_base}</div>
                  <div className="section-desc">Margin {ln.margin_pct.toFixed(1)}%</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
