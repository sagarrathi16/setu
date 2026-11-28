import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { BuyerPublicSheet } from '../components/BuyerPublicSheet';
import type { BuyerQuotePublic } from '../types';

const SAMPLE_BUYER_QUOTE: BuyerQuotePublic = {
  quote_id: 'QUO-2026-0001',
  created_at: '2026-11-28T03:00:00Z',
  valid_until: '2026-11-30T03:00:00Z',
  buyer_name: 'Apex Pharma Pvt Ltd',
  buyer_city: 'Bhiwandi',
  transit_days: 'Next Day',
  gst_mode: 'inclusive',
  total_weight_kg: 4352.0,
  freight_inr: 9139.2,
  freight_gst_inr: 1645.06,
  total_taxable_inr: 1293920.0,
  total_gst_inr: 232905.6,
  grand_total_inr: 1526825.6,
  lines: [
    {
      sku_code: 'PIPE-SS304-ERW-50NB-SCH40',
      name: 'SS 304 ERW Pipe 2 inch Sch 40',
      grade_or_spec: 'SS 304',
      size_label: '2 inch Sch 40',
      hsn_code: '7306',
      qty_display: '800 m (4,352.0 kg · 134 × 6m pipes)',
      unit_price_inr: 348.1,
      taxable_amount_inr: 1284780.8,
      gst_rate: 18,
      gst_amount_inr: 231260.54,
      line_total_inr: 1516041.34,
    },
  ],
};

describe('BuyerPublicSheet privacy & guard lock behavior', () => {
  it('disables Dispatch and export links cleanly when AMBER_MARGIN_GUARD is locked', () => {
    render(
      <BuyerPublicSheet
        buyerQuote={SAMPLE_BUYER_QUOTE}
        guardStatus="AMBER_LOCKED"
        overrideApproved={false}
        dispatchedData={null}
        isBusy={false}
        onDispatch={vi.fn()}
      />,
    );

    const dispatchBtn = screen.getByRole('button', { name: /Dispatch Locked \(409\)/i });
    expect(dispatchBtn).toBeDisabled();
    expect(screen.getByText('QUO-2026-0001')).toBeInTheDocument();
  });

  it('never renders private cost, supplier, or margin terminology inside Buyer Preview', () => {
    const { container } = render(
      <BuyerPublicSheet
        buyerQuote={SAMPLE_BUYER_QUOTE}
        guardStatus="GREEN_READY"
        overrideApproved={false}
        dispatchedData={null}
        isBusy={false}
        onDispatch={vi.fn()}
      />,
    );

    const text = container.textContent || '';
    expect(text).not.toMatch(/Jindal Stainless|factory_cost|Floor Margin|Rate Age/i);
    const dispatchBtn = screen.getByRole('button', { name: /Dispatch & Generate wa\.me/i });
    expect(dispatchBtn).toBeEnabled();
  });
});
