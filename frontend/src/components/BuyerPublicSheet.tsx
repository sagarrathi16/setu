import { Check, Copy, ExternalLink, FileSpreadsheet, Lock, Printer, Send } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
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
  const dispatchSectionRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (dispatchedData && dispatchSectionRef.current) {
      dispatchSectionRef.current.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' });
    }
  }, [dispatchedData]);

  if (!buyerQuote) {
    return (
      <aside className="paper-sheet" aria-label="Buyer Public Quotation Sheet">
        <div className="section-title">Quotation Preview</div>
        <p className="section-desc">Enter an RFQ or click a sample clip to generate a buyer-safe quote.</p>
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
          <h2 className="section-title tabular" style={{ margin: 0 }}>
            {buyerQuote.quote_id}
          </h2>
          <div className="section-desc">{buyerQuote.buyer_name}</div>
        </div>

        <div style={{ textAlign: 'right', whiteSpace: 'nowrap', flexShrink: 0 }}>
          <span className="tag-chip">{buyerQuote.gst_mode === 'inclusive' ? 'GST Inclusive' : 'GST Extra'}</span>
          <div className="section-desc tabular" style={{ marginTop: 4 }}>
            {buyerQuote.buyer_city} · {buyerQuote.total_weight_kg.toLocaleString('en-IN')} kg
          </div>
        </div>
      </div>

      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Item</th>
              <th className="num">Rate</th>
              <th className="num">GST</th>
              <th className="num">Total</th>
            </tr>
          </thead>
          <tbody>
            {buyerQuote.lines.map((ln) => (
              <tr key={ln.sku_code}>
                <td>
                  <div style={{ fontWeight: 600 }}>{ln.name}</div>
                  <div className="section-desc">
                    {ln.qty_display} · HSN {ln.hsn_code}
                  </div>
                </td>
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
          <span>Freight ({buyerQuote.buyer_city})</span>
          <span className="tabular">{inr(buyerQuote.freight_inr)}</span>
        </div>
        <div className="total-row">
          <span>Taxable</span>
          <span className="tabular">{inr(buyerQuote.total_taxable_inr)}</span>
        </div>
        <div className="total-row">
          <span>GST</span>
          <span className="tabular">{inr(buyerQuote.total_gst_inr)}</span>
        </div>
        <div className="total-row is-grand">
          <span>Total</span>
          <span className="tabular">{inr(buyerQuote.grand_total_inr)}</span>
        </div>
      </div>

      <div className="action-dock" style={{ marginTop: 16 }}>
        <button
          type="button"
          className="btn btn-primary"
          disabled={isBusy || dispatchLocked}
          onClick={() => void onDispatch()}
          title={dispatchLocked ? 'Resolve AMBER_MARGIN_GUARD or override first' : 'Generate WhatsApp dispatch'}
        >
          {dispatchLocked ? <Lock size={14} /> : <Send size={14} />}
          <span>{dispatchLocked ? 'Dispatch Locked (409)' : 'Dispatch & Generate wa.me'}</span>
        </button>

        <a
          className="btn btn-outline"
          href={dispatchLocked ? undefined : `/api/quotes/${encodeURIComponent(buyerQuote.quote_id)}/export/html`}
          target="_blank"
          rel="noreferrer"
          style={{ textDecoration: 'none', pointerEvents: dispatchLocked ? 'none' : 'auto', opacity: dispatchLocked ? 0.45 : 1 }}
        >
          <Printer size={14} />
          <span>Formal Quote</span>
        </a>

        <a
          className="btn btn-outline"
          href={dispatchLocked ? undefined : `/api/quotes/${encodeURIComponent(buyerQuote.quote_id)}/export/tally_csv`}
          download={`${buyerQuote.quote_id}-tally.csv`}
          style={{ textDecoration: 'none', pointerEvents: dispatchLocked ? 'none' : 'auto', opacity: dispatchLocked ? 0.45 : 1 }}
        >
          <FileSpreadsheet size={14} />
          <span>Tally CSV</span>
        </a>
      </div>

      {dispatchedData && (
        <div ref={dispatchSectionRef} style={{ marginTop: 12 }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
            <span className="tag-chip is-ok">WhatsApp Slip Ready</span>
            <button type="button" className="btn btn-tonal" onClick={handleCopyWa}>
              {copied ? <Check size={14} /> : <Copy size={14} />}
              <span>{copied ? 'Copied WhatsApp Text' : 'Copy WhatsApp Text'}</span>
            </button>
            <a
              className="btn btn-primary"
              href={dispatchedData.wa_me_url}
              target="_blank"
              rel="noreferrer"
              style={{ textDecoration: 'none' }}
            >
              <ExternalLink size={14} />
              <span>Open wa.me</span>
            </a>
          </div>
          <pre className="whatsapp-preview">{dispatchedData.whatsapp_text}</pre>
        </div>
      )}
    </aside>
  );
}
