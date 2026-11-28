import { RefreshCw, Search } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { fetchCatalog, sendRateCommand, updateSkuRate } from '../api/client';
import type { CatalogSku } from '../types';

const inr = (v: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(v);

export function CostVaultView({ onVaultChanged }: { onVaultChanged: () => void }) {
  const [items, setItems] = useState<CatalogSku[]>([]);
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [staleOnly, setStaleOnly] = useState(false);
  const [rateCmd, setRateCmd] = useState('');
  const [notice, setNotice] = useState<string | null>(null);
  const [editingCost, setEditingCost] = useState<Record<number, string>>({});

  const load = useCallback(async () => {
    const res = await fetchCatalog({ q: query, category, stale_only: staleOnly });
    setItems(res.items);
  }, [query, category, staleOnly]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleBulkCommand = async () => {
    if (rateCmd.trim().length < 3) return;
    try {
      const res = await sendRateCommand(rateCmd);
      setNotice(`Updated ${res.updated_count} SKU rates & cleared staleness locks.`);
      setRateCmd('');
      await load();
      onVaultChanged();
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Rate command failed');
    }
  };

  const handleRowSave = async (sku: CatalogSku) => {
    const val = Number(editingCost[sku.sku_id] ?? sku.factory_cost_inr);
    if (!(val > 0)) return;
    await updateSkuRate(sku.sku_id, val);
    setNotice(`Refreshed ${sku.sku_code} to INR ${val.toFixed(2)} (Age reset to 0d).`);
    await load();
    onVaultChanged();
  };

  return (
    <section className="hero-surface">
      <div className="section-header">
        <div>
          <h1 className="section-title">Supplier-Owned Private Cost Vault ({items.length} shown)</h1>
          <p className="section-desc">
            SQLite FTS5 internal rate ledger — factory purchase costs and floor margins never cross the Buyer serializer boundary.
          </p>
        </div>
      </div>

      <div className="composer-meta-row" style={{ marginBottom: 14 }}>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <Search size={18} style={{ color: 'var(--md-on-surface-variant)' }} />
          <input
            aria-label="Search SKU vault"
            className="field-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search alloy, size, HSN (e.g. 'SS 304 50nb', '4819', 'copper 25 sqmm')"
          />
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {(['', 'pipe', 'fitting', 'cable', 'packaging'] as const).map((cat) => (
            <button
              key={cat || 'all'}
              type="button"
              className={`mode-btn ${category === cat && !staleOnly ? 'is-active' : ''}`}
              onClick={() => {
                setCategory(cat);
                setStaleOnly(false);
              }}
            >
              {cat === '' ? 'All SKUs' : cat.charAt(0).toUpperCase() + cat.slice(1)}
            </button>
          ))}
          <button
            type="button"
            className={`mode-btn ${staleOnly ? 'is-active' : ''}`}
            onClick={() => setStaleOnly((s) => !s)}
          >
            Stale &gt;7d Only
          </button>
        </div>
      </div>

      <div className="card-surface" style={{ marginBottom: 16 }}>
        <div className="action-dock" style={{ marginTop: 0 }}>
          <input
            aria-label="Bulk cost command"
            className="field-input"
            style={{ flex: 1, minWidth: 260 }}
            value={rateCmd}
            onChange={(e) => setRateCmd(e.target.value)}
            placeholder="Quick Spoken/Text Command: 'copper cable cost 805 kar do' or 'SS 316 rate update 345'"
          />
          <button type="button" className="btn btn-primary" onClick={() => void handleBulkCommand()}>
            <RefreshCw size={15} />
            <span>Run Cost Update Command</span>
          </button>
        </div>
        {notice && (
          <div className="section-desc" style={{ marginTop: 8, color: 'var(--md-secondary)', fontWeight: 600 }}>
            {notice}
          </div>
        )}
      </div>

      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>SKU &amp; Spec</th>
              <th>Vendor</th>
              <th className="num">HSN / GST</th>
              <th className="num">Factory Cost</th>
              <th className="num">List Price</th>
              <th className="num">Age Status</th>
              <th className="num">Quick Refresh</th>
            </tr>
          </thead>
          <tbody>
            {items.slice(0, 60).map((sku) => (
              <tr key={sku.sku_id}>
                <td>
                  <div style={{ fontWeight: 700 }}>{sku.name}</div>
                  <div className="section-desc">
                    {sku.sku_code} · MOQ {sku.moq} {sku.unit_base}
                    {sku.kg_per_meter > 0 ? ` · ${sku.kg_per_meter} kg/m` : ''}
                  </div>
                </td>
                <td>{sku.supplier_vendor}</td>
                <td className="num tabular">
                  {sku.hsn_code} · {sku.gst_rate}%
                </td>
                <td className="num tabular">{inr(sku.factory_cost_inr)}</td>
                <td className="num tabular">{inr(sku.list_price_inr)}</td>
                <td className="num">
                  <span className={`tag-chip ${sku.stale_flag ? 'is-warn' : 'is-ok'}`}>
                    {sku.rate_age_days}d {sku.stale_flag ? 'STALE' : 'FRESH'}
                  </span>
                </td>
                <td className="num">
                  <div style={{ display: 'inline-flex', gap: 6, alignItems: 'center' }}>
                    <input
                      aria-label={`New cost for ${sku.sku_code}`}
                      type="number"
                      className="field-input tabular"
                      style={{ width: 92, minHeight: 34, padding: '4px 8px' }}
                      value={editingCost[sku.sku_id] ?? String(sku.factory_cost_inr)}
                      onChange={(e) =>
                        setEditingCost((prev) => ({ ...prev, [sku.sku_id]: e.target.value }))
                      }
                    />
                    <button
                      type="button"
                      className="btn btn-tonal"
                      style={{ minHeight: 34, padding: '0 12px', fontSize: 12.5 }}
                      onClick={() => void handleRowSave(sku)}
                    >
                      Save
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
