import { RefreshCw, Search } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { fetchCatalog, sendRateCommand, updateSkuRate } from '../api/client';
import type { CatalogSku } from '../types';

const inr = (v: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(v);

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
      setNotice(`Updated ${res.updated_count} items.`);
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
    setNotice(`${sku.name} cost updated to ${inr(val)}.`);
    await load();
    onVaultChanged();
  };

  return (
    <section className="hero-surface">
      <div className="section-header">
        <h1 className="section-title">Private Rate List ({items.length})</h1>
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
              {cat === '' ? 'All' : cat.charAt(0).toUpperCase() + cat.slice(1)}
            </button>
          ))}
          <button
            type="button"
            className={`mode-btn ${staleOnly ? 'is-active' : ''}`}
            onClick={() => setStaleOnly((s) => !s)}
          >
            Old (&gt;7d)
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 10, marginBottom: 14 }}>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <Search size={17} style={{ color: 'var(--md-on-surface-variant)' }} />
          <input
            aria-label="Search rate list"
            className="field-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search item, size, HSN (e.g. 'SS 304 2 inch', '4819')"
          />
        </div>

        <div style={{ display: 'flex', gap: 8 }}>
          <input
            aria-label="Quick bulk update"
            className="field-input"
            value={rateCmd}
            onChange={(e) => setRateCmd(e.target.value)}
            placeholder="Bulk update: copper cable cost 805 kar do"
          />
          <button type="button" className="btn btn-primary" onClick={() => void handleBulkCommand()}>
            <RefreshCw size={14} />
            <span>Update</span>
          </button>
        </div>
      </div>

      {notice && (
        <div className="section-desc" style={{ marginBottom: 10, color: 'var(--md-secondary)', fontWeight: 600 }}>
          {notice}
        </div>
      )}

      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Item</th>
              <th>Supplier</th>
              <th className="num">GST</th>
              <th className="num">Your Cost</th>
              <th className="num">Selling Rate</th>
              <th className="num">Updated</th>
              <th className="num">Edit Cost</th>
            </tr>
          </thead>
          <tbody>
            {items.slice(0, 60).map((sku) => (
              <tr key={sku.sku_id}>
                <td>
                  <div style={{ fontWeight: 600 }}>{sku.name}</div>
                  <div className="section-desc">HSN {sku.hsn_code}</div>
                </td>
                <td>{sku.supplier_vendor}</td>
                <td className="num tabular">{sku.gst_rate}%</td>
                <td className="num tabular">{inr(sku.factory_cost_inr)}</td>
                <td className="num tabular">{inr(sku.list_price_inr)}</td>
                <td className="num">
                  <span className={`tag-chip ${sku.stale_flag ? 'is-warn' : 'is-ok'}`}>
                    {sku.rate_age_days}d {sku.stale_flag ? 'Old' : 'Fresh'}
                  </span>
                </td>
                <td className="num">
                  <div style={{ display: 'inline-flex', gap: 6, alignItems: 'center' }}>
                    <input
                      aria-label={`New cost for ${sku.sku_code}`}
                      type="number"
                      className="field-input tabular"
                      style={{ width: 84, minHeight: 34, padding: '4px 8px' }}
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
