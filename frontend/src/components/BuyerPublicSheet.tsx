import { Check, Copy, ExternalLink, FileSpreadsheet, Lock, Printer, Send } from 'lucide-react';
import { useState } from 'react';
import type { BuyerQuotePublic, DispatchQuoteResponse, GuardStatus } from '../types';

interface BuyerPublicSheetProps {
  buyerQuote: BuyerQuotePublic | null;
  guardStatus: GuardStatus | null;
  overrideApproved: boolean;
  dispatchedData: DispatchQuoteResponse | null;
  isBusy: boolean;
  onDispatch: () => Promise<void>;
}

const inr = (v: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(v);

export function BuyerPublicSheet({
  buyerQuote,
  guardStatus,
  overrideApproved,
  dispatchedData,
  isBusy,
  onDispatch,
}: BuyerPublicSheetProps) {
  const [copied, setCopied] = useState(false);

  if (!buyerQuote) {
    return (
      <aside className="paper-sheet" aria-label="Buyer Public Quotation Sheet">
        <div className="section-title">Buyer Public Quotation Preview</div>
        <p className="section-desc">
          Formal buyer-safe commercial sheet appears here with 0% leakage of factory purchase costs, supplier mills, or
          margin floors.
        </p>
      </aside>
    );
  }

  const dispatchLocked = guardStatus === 'AMBER_LOCKED' && !overrideApproved;

  const handleCopyWa = async () => {
    if (!dispatchedData) return;
    try {
      await navigator.clipboard.writeText(dispatchedData.whatsapp_text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  return (
    <aside className="paper-sheet" aria-label="Buyer Public Quotation Sheet">
      <div className="buyer-doc-header">
        <div>
          <div style={{ fontSize: 12, fontWeight: 700, color: 'var(--md-primary)' }}>COMMERCIAL QUOTATION</div>
          <h2 className="section-title tabular" style={{ marginTop: 2 }}>
            {buyerQuote.quote_id}
          </h2>
          <div className="section-desc">
            Buyer: <strong>{buyerQuote.buyer_name}</strong> · Zero internal cost/margin fields
          </div>
        </div>

        <div style={{ textAlign: 'right', whiteSpace: 'nowrap', flexShrink: 0 }}>
          <span className="tag-chip">{buyerQuote.gst_mode === 'inclusive' ? 'GST Inclusive' : 'GST Extra'}</span>
          <div className="section-desc" style={{ marginTop: 4 }}>
            {buyerQuote.buyer_city} ({buyerQuote.transit_days})
          </div>
          <div className="section-desc tabular">Est. Wt: {buyerQuote.total_weight_kg.toLocaleString('en-IN')} kg</div>
        </div>
      </div>

      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Specification</th>
              <th className="num">HSN</th>
              <th className="num">Buyer Rate</th>
              <th className="num">GST</th>
              <th className="num">Line Total</th>
            </tr>
          </thead>
          <tbody>
            {buyerQuote.lines.map((ln) => (
              <tr key={ln.sku_code}>
                <td>
                  <div style={{ fontWeight: 700 }}>{ln.name}</div>
                  <div className="section-desc">{ln.qty_display}</div>
                </td>
                <td className="num tabular">{ln.hsn_code}</td>
                <td className="num tabular">{inr(ln.unit_price_inr)}</td>
                <td className="num tabular">{ln.gst_rate}%</td>
                <td className="num tabular" style={{ fontWeight: 700 }}>
                  {inr(ln.line_total_inr)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="buyer-totals">
        <div className="total-row">
          <span>Corridor Freight ({buyerQuote.buyer_city})</span>
          <span className="tabular">{inr(buyerQuote.freight_inr)}</span>
        </div>
        <div className="total-row">
          <span>Total Taxable Value</span>
          <span className="tabular">{inr(buyerQuote.total_taxable_inr)}</span>
        </div>
        <div className="total-row">
          <span>Total GST (Materials + Freight)</span>
          <span className="tabular">{inr(buyerQuote.total_gst_inr)}</span>
        </div>
        <div className="total-row is-grand">
          <span>Grand Total</span>
          <span className="tabular">{inr(buyerQuote.grand_total_inr)}</span>
        </div>
      </div>

      <div className="action-dock" style={{ marginTop: 18 }}>
        <button
          type="button"
          className="btn btn-primary"
          disabled={isBusy || dispatchLocked}
          onClick={() => void onDispatch()}
          title={dispatchLocked ? 'Resolve AMBER_MARGIN_GUARD or approve override first' : 'Unlock & prepare wa.me dispatch'}
        >
          {dispatchLocked ? <Lock size={15} /> : <Send size={15} />}
          <span>{dispatchLocked ? 'Dispatch Locked (409)' : 'Dispatch & Generate wa.me'}</span>
        </button>

        <a
          className={`btn btn-outline ${dispatchLocked ? 'is-disabled' : ''}`}
          href={dispatchLocked ? undefined : `/api/quotes/${encodeURIComponent(buyerQuote.quote_id)}/export/html`}
          target="_blank"
          rel="noreferrer"
          style={{ textDecoration: 'none', pointerEvents: dispatchLocked ? 'none' : 'auto', opacity: dispatchLocked ? 0.45 : 1 }}
        >
          <Printer size={15} />
          <span>Formal Quote Card</span>
        </a>

        <a
          className="btn btn-outline"
          href={dispatchLocked ? undefined : `/api/quotes/${encodeURIComponent(buyerQuote.quote_id)}/export/tally_csv`}
          download={`${buyerQuote.quote_id}-tally.csv`}
          style={{ textDecoration: 'none', pointerEvents: dispatchLocked ? 'none' : 'auto', opacity: dispatchLocked ? 0.45 : 1 }}
        >
          <FileSpreadsheet size={15} />
          <span>Tally CSV</span>
        </a>
      </div>

      {dispatchedData && (
        <div style={{ marginTop: 14 }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <button type="button" className="btn btn-tonal" onClick={handleCopyWa}>
              {copied ? <Check size={15} /> : <Copy size={15} />}
              <span>{copied ? 'Copied WhatsApp Text' : 'Copy WhatsApp Text'}</span>
            </button>
            <a
              className="btn btn-outline"
              href={dispatchedData.wa_me_url}
              target="_blank"
              rel="noreferrer"
              style={{ textDecoration: 'none' }}
            >
              <ExternalLink size={15} />
              <span>Open wa.me Link</span>
            </a>
          </div>
          <pre className="whatsapp-preview">{dispatchedData.whatsapp_text}</pre>
        </div>
      )}
    </aside>
  );
}
