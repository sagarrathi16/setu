import { CheckCircle2, Download, LayoutGrid, List, Search, Sparkles } from 'lucide-react';
import { useEffect, useState } from 'react';
import { fetchWisprPack } from '../api/client';
import type { WisprPack } from '../types';

const SHORT_SCENARIO_LABELS: Record<string, string> = {
  'cmp-ss304': 'SS 304 Pipe',
  'cmp-cable': 'Copper Cable',
  'cmp-carton': 'Carton 5% GST',
};

export function WisprPackView() {
  const [pack, setPack] = useState<WisprPack | null>(null);
  const [catFilter, setCatFilter] = useState<string>('All');
  const [query, setQuery] = useState('');
  const [viewMode, setViewMode] = useState<'box' | 'list'>('box');
  const [activeCompareId, setActiveCompareId] = useState<string>('cmp-ss304');

  useEffect(() => {
    void fetchWisprPack().then(setPack);
  }, []);

  if (!pack) {
    return (
      <section className="hero-surface">
        <div className="section-title">Loading Voice Pack...</div>
      </section>
    );
  }

  const categories = ['All', ...Array.from(new Set(pack.terms.map((t) => t.category)))];
  const visibleTerms = pack.terms.filter((t) => {
    if (catFilter !== 'All' && t.category !== catFilter) return false;
    if (!query.trim()) return true;
    const q = query.trim().toLowerCase();
    return t.term.toLowerCase().includes(q) || t.spoken_hint.toLowerCase().includes(q) || t.category.toLowerCase().includes(q);
  });
  const activeCompare = pack.comparisons.find((c) => c.id === activeCompareId) || pack.comparisons[0];

  return (
    <section className="stack-col">
      <div className="hero-surface">
        <div className="section-header">
          <div>
            <h1 className="section-title">Normal Voice Typing vs. Wispr Dictionary</h1>
            <p className="section-desc">
              Teaches Wispr Flow Desktop all {pack.term_count} Indian pipe grades, cable ratings, HSN codes &amp; industrial hubs.
            </p>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <a
              className="btn btn-primary"
              href="/api/wispr/dictionary.csv"
              download="wispr-bhaavbol-100.csv"
              style={{ textDecoration: 'none' }}
            >
              <Download size={15} />
              <span>Download CSV for Wispr ({pack.term_count} words)</span>
            </a>
            <a
              className="btn btn-outline"
              href="/api/wispr/dictionary.json?download=true"
              download="wispr-bhaavbol-100.json"
              style={{ textDecoration: 'none' }}
            >
              <span>JSON</span>
            </a>
          </div>
        </div>

        <div className="mode-toggle-row" style={{ marginBottom: 16 }} role="tablist" aria-label="Voice accuracy examples">
          {pack.comparisons.map((cmp) => (
            <button
              key={cmp.id}
              type="button"
              role="tab"
              aria-selected={cmp.id === activeCompare.id}
              className={`mode-btn ${cmp.id === activeCompare.id ? 'is-active' : ''}`}
              onClick={() => setActiveCompareId(cmp.id)}
            >
              {SHORT_SCENARIO_LABELS[cmp.id] || cmp.scenario}
            </button>
          ))}
        </div>

        <div className="compare-grid">
          <div className="compare-box">
            <div style={{ fontWeight: 700, marginBottom: 8, fontSize: 14 }}>Without Dictionary</div>
            <p className="compare-quote">&ldquo;{activeCompare.generic_asr}&rdquo;</p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {activeCompare.spec_errors_generic.map((err) => (
                <span key={err} className="tag-chip is-danger">
                  {err.replace('->', '→')}
                </span>
              ))}
            </div>
          </div>

          <div className="compare-box is-wispr">
            <div style={{ fontWeight: 700, marginBottom: 8, fontSize: 14, display: 'flex', alignItems: 'center', gap: 6 }}>
              <CheckCircle2 size={16} />
              <span>With Wispr Dictionary</span>
            </div>
            <p className="compare-quote">&ldquo;{activeCompare.wispr_dictionary}&rdquo;</p>
            <span className="tag-chip" style={{ background: 'rgba(255,255,255,0.78)', color: '#14532d' }}>
              <Sparkles size={12} />
              <span>{activeCompare.accuracy_delta}</span>
            </span>
          </div>
        </div>
      </div>

      <div className="card-surface">
        <div className="section-header" style={{ marginBottom: 12 }}>
          <h2 className="section-title" style={{ fontSize: 16 }}>
            Included Words ({visibleTerms.length} of {pack.term_count})
          </h2>

          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 10 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, minWidth: 220 }}>
              <Search size={16} style={{ color: 'var(--md-on-surface-variant)' }} />
              <input
                aria-label="Filter dictionary words"
                className="field-input"
                style={{ minHeight: 36, padding: '6px 12px' }}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Find word (e.g. 304, Bhiwandi)"
              />
            </div>

            <div className="mode-toggle-row" role="group" aria-label="Dictionary view layout">
              <button
                type="button"
                className={`mode-btn ${viewMode === 'box' ? 'is-active' : ''}`}
                style={{ minHeight: 32, padding: '0 12px', display: 'inline-flex', alignItems: 'center', gap: 6 }}
                onClick={() => setViewMode('box')}
              >
                <LayoutGrid size={14} />
                <span>Boxes</span>
              </button>
              <button
                type="button"
                className={`mode-btn ${viewMode === 'list' ? 'is-active' : ''}`}
                style={{ minHeight: 32, padding: '0 12px', display: 'inline-flex', alignItems: 'center', gap: 6 }}
                onClick={() => setViewMode('list')}
              >
                <List size={14} />
                <span>List</span>
              </button>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 14 }}>
          {categories.slice(0, 9).map((c) => (
            <button
              key={c}
              type="button"
              className={`mode-btn ${catFilter === c ? 'is-active' : ''}`}
              style={{ minHeight: 32, padding: '0 12px', fontSize: 12.5 }}
              onClick={() => setCatFilter(c)}
            >
              {c}
            </button>
          ))}
        </div>

        {viewMode === 'box' ? (
          <div className="term-grid">
            {visibleTerms.map((t) => (
              <div key={t.term} className="term-card">
                <div className="term-card-top">
                  <strong style={{ fontSize: 14 }}>{t.term}</strong>
                  <span className="tag-chip" style={{ fontSize: 11, padding: '2px 8px' }}>
                    {t.category}
                  </span>
                </div>
                <div className="section-desc" style={{ fontSize: 12.5 }}>
                  &ldquo;{t.spoken_hint}&rdquo;
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="term-list">
            {visibleTerms.map((t, idx) => (
              <div key={t.term} className="term-list-row">
                <div className="term-list-left">
                  <span className="section-desc tabular" style={{ minWidth: 26 }}>
                    {idx + 1}.
                  </span>
                  <strong style={{ fontSize: 14 }}>{t.term}</strong>
                  <span className="tag-chip" style={{ fontSize: 11, padding: '2px 8px' }}>
                    {t.category}
                  </span>
                </div>
                <div className="section-desc" style={{ fontSize: 13 }}>
                  Say: &ldquo;{t.spoken_hint}&rdquo;
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
