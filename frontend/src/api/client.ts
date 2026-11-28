import type {
  CatalogSku,
  DispatchQuoteResponse,
  EvaluateQuoteResponse,
  GuardReason,
  RuntimeStatus,
  WavFixture,
  WisprPack,
} from '../types';

export interface DispatchConflictError {
  status: 409;
  error: string;
  message: string;
  guard_reasons: GuardReason[];
}

export async function fetchStatus(): Promise<RuntimeStatus> {
  const res = await fetch('/api/status');
  if (!res.ok) throw new Error(`Status check failed (${res.status})`);
  return res.json();
}

export async function fetchCatalog(params: {
  q?: string;
  category?: string;
  stale_only?: boolean;
}): Promise<{ count: number; items: CatalogSku[] }> {
  const usp = new URLSearchParams();
  if (params.q) usp.set('q', params.q);
  if (params.category) usp.set('category', params.category);
  if (params.stale_only) usp.set('stale_only', 'true');
  const res = await fetch(`/api/catalog?${usp.toString()}`);
  if (!res.ok) throw new Error(`Catalog fetch failed (${res.status})`);
  return res.json();
}

export async function updateSkuRate(
  skuId: number,
  factoryCostInr: number,
  listPriceInr?: number,
): Promise<{ updated: CatalogSku }> {
  const res = await fetch(`/api/catalog/${skuId}/rate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      factory_cost_inr: factoryCostInr,
      list_price_inr: listPriceInr ?? null,
    }),
  });
  if (!res.ok) throw new Error(`Rate update failed (${res.status})`);
  return res.json();
}

export async function sendRateCommand(commandText: string): Promise<{
  parsed_command: Record<string, unknown>;
  updated_count: number;
  updated_items: CatalogSku[];
}> {
  const res = await fetch('/api/catalog/rate-command', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ command_text: commandText }),
  });
  const payload = await res.json();
  if (!res.ok) {
    throw new Error(payload.detail || `Rate command failed (${res.status})`);
  }
  return payload;
}

export async function evaluateQuote(params: {
  raw_text: string;
  buyer_name: string;
  source_channel: 'wispr_bar' | 'whatsapp_paste' | 'indiamart_paste' | 'wav_fixture' | 'live_mic';
}): Promise<EvaluateQuoteResponse> {
  const res = await fetch('/api/quotes/evaluate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Evaluation failed (${res.status})`);
  }
  return res.json();
}

export async function dispatchQuote(
  quoteId: string,
  overrideApproved = false,
  overrideNote = '',
): Promise<{ ok: true; data: DispatchQuoteResponse } | { ok: false; conflict: DispatchConflictError }> {
  const res = await fetch(`/api/quotes/${encodeURIComponent(quoteId)}/dispatch`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      override_approved: overrideApproved,
      override_note: overrideNote,
    }),
  });
  const payload = await res.json();
  if (res.status === 409) {
    return { ok: false, conflict: { status: 409, ...payload } };
  }
  if (!res.ok) {
    throw new Error(payload.message || payload.detail || `Dispatch failed (${res.status})`);
  }
  return { ok: true, data: payload };
}

export async function fetchFixtures(): Promise<WavFixture[]> {
  const res = await fetch('/api/fixtures');
  if (!res.ok) throw new Error(`Failed loading audio fixtures (${res.status})`);
  const data = await res.json();
  return data.fixtures;
}

export async function transcribeFixtureOrAudio(
  opts:
    | { fixtureId: string }
    | { wavBlob: Blob; filename?: string; provider?: 'auto' | 'sarvam' | 'groq' | 'deepgram' },
): Promise<{
  ok: boolean;
  provider_used: string;
  provider_key?: string;
  transcript?: string;
  raw_transcript?: string;
  available_providers?: string[];
  rescued_by_fallback?: boolean;
  keyless_fallback: boolean;
  notice?: string;
  error_code?: string;
}> {
  const fd = new FormData();
  if ('fixtureId' in opts) {
    fd.append('fixture_id', opts.fixtureId);
  } else {
    fd.append('file', opts.wavBlob, opts.filename || 'mic.wav');
    if (opts.provider) {
      fd.append('provider', opts.provider);
    }
  }
  const res = await fetch('/api/asr/transcribe', {
    method: 'POST',
    body: fd,
  });
  if (!res.ok) throw new Error(`ASR request failed (${res.status})`);
  return res.json();
}

export async function fetchWisprPack(): Promise<WisprPack> {
  const res = await fetch('/api/wispr/dictionary.json');
  if (!res.ok) throw new Error(`Wispr dictionary fetch failed (${res.status})`);
  return res.json();
}
