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
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(v);

export function BuyerPublicSheet({
  buyerQuote,
  guardStatus,
  overrideApproved,
  dispatchedData,
  isBusy,
  onDispatch,
}: BuyerPublicSheetProps) {
  const [copied, setCopied] = useState(false);
  const dispatchRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (dispatchedData && dispatchRef.current) {
      dispatchRef.current.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' });
    }
  }, [dispatchedData]);

  if (!buyerQuote) {
    return (
      <aside className="receipt-card" aria-label="Buyer Public Quotation Sheet">
        <div className="section-title">Customer Quote</div>
        <p className="section-desc">Enter an inquiry or tap a sample clip to preview your WhatsApp quotation.</p>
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
    <aside className="receipt-card" aria-label="Buyer Public Quotation Sheet">
      <div className="receipt-head">
        <div>
          <h2 className="section-title tabular" style={{ margin: 0 }}>
            {buyerQuote.quote_id}
          </h2>
          <div className="section-desc">{buyerQuote.buyer_name}</div>
        </div>

        <div style={{ textAlign: 'right', flexShrink: 0 }}>
          <span className="tag-chip">{buyerQuote.gst_mode === 'inclusive' ? 'GST Incl.' : 'GST Extra'}</span>
          <div className="section-desc tabular" style={{ marginTop: 4 }}>
            {buyerQuote.buyer_city} · {buyerQuote.total_weight_kg.toLocaleString('en-IN')} kg
          </div>
        </div>
      </div>

      <div className="receipt-list">
        {buyerQuote.lines.map((ln) => (
          <div key={ln.sku_code} className="receipt-item">
            <div style={{ minWidth: 0 }}>
              <div style={{ fontWeight: 700, fontSize: 14.5 }}>{ln.name}</div>
              <div className="section-desc" style={{ marginTop: 2 }}>
                {ln.qty_display}
              </div>
              <div className="section-desc tabular">
                Rate {inr(ln.unit_price_inr)} · HSN {ln.hsn_code} · GST {ln.gst_rate}%
              </div>
            </div>

            <div className="tabular" style={{ fontWeight: 700, fontSize: 15, whiteSpace: 'nowrap' }}>
              {inr(ln.line_total_inr)}
            </div>
          </div>
        ))}
      </div>

      <div className="receipt-totals">
        <div className="total-row">
          <span>Delivery ({buyerQuote.buyer_city})</span>
          <span className="tabular">{inr(buyerQuote.freight_inr)}</span>
        </div>
        <div className="total-row">
          <span>GST Total</span>
          <span className="tabular">{inr(buyerQuote.total_gst_inr)}</span>
        </div>
        <div className="total-row is-grand">
          <span>Total</span>
          <span className="tabular">{inr(buyerQuote.grand_total_inr)}</span>
        </div>
      </div>

      <div className="action-dock" style={{ marginTop: 18 }}>
        <button
          type="button"
          className="btn btn-whatsapp"
          disabled={isBusy || dispatchLocked}
          onClick={() => void onDispatch()}
          title={dispatchLocked ? 'Update rate or tap Send Anyway first' : 'Prepare WhatsApp message'}
        >
          {dispatchLocked ? <Lock size={14} /> : <Send size={14} />}
          <span>{dispatchLocked ? 'Unlock Rate to Send' : 'Send on WhatsApp'}</span>
        </button>

        <a
          className="btn btn-outline"
          href={dispatchLocked ? undefined : `/api/quotes/${encodeURIComponent(buyerQuote.quote_id)}/export/html`}
          target="_blank"
          rel="noreferrer"
          style={{ textDecoration: 'none', pointerEvents: dispatchLocked ? 'none' : 'auto', opacity: dispatchLocked ? 0.45 : 1 }}
        >
          <Printer size={14} />
          <span>Print Quote</span>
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
        <div ref={dispatchRef} className="whatsapp-card">
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
            <strong style={{ fontSize: 13.5 }}>Ready for WhatsApp</strong>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className="btn btn-outline" style={{ minHeight: 34, padding: '0 12px', fontSize: 12.5 }} onClick={handleCopyWa}>
                {copied ? <Check size={13} /> : <Copy size={13} />}
                <span>{copied ? 'Copied' : 'Copy Text'}</span>
              </button>
              <a
                className="btn btn-whatsapp"
                style={{ minHeight: 34, padding: '0 14px', fontSize: 12.5, textDecoration: 'none' }}
                href={dispatchedData.wa_me_url}
                target="_blank"
                rel="noreferrer"
              >
                <ExternalLink size={13} />
                <span>Open WhatsApp</span>
              </a>
            </div>
          </div>
          <pre className="whatsapp-preview">{dispatchedData.whatsapp_text}</pre>
        </div>
      )}
    </aside>
  );
}
