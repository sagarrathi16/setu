import { CheckCircle2, Download, Sparkles } from 'lucide-react';
import { useEffect, useState } from 'react';
import { fetchWisprPack } from '../api/client';
import type { WisprPack } from '../types';

export function WisprPackView() {
  const [pack, setPack] = useState<WisprPack | null>(null);
  const [catFilter, setCatFilter] = useState<string>('All');
  const [activeCompareId, setActiveCompareId] = useState<string>('cmp-ss304');

  useEffect(() => {
    void fetchWisprPack().then(setPack);
  }, []);

  if (!pack) {
    return (
      <section className="hero-surface">
        <div className="section-title">Loading Wispr 100-Term Dictionary...</div>
      </section>
    );
  }

  const categories = ['All', ...Array.from(new Set(pack.terms.map((t) => t.category)))];
  const visibleTerms = catFilter === 'All' ? pack.terms : pack.terms.filter((t) => t.category === catFilter);
  const activeCompare = pack.comparisons.find((c) => c.id === activeCompareId) || pack.comparisons[0];

  return (
    <section className="stack-col">
      <div className="hero-surface">
        <div className="section-header">
          <h1 className="section-title">Generic ASR vs. Wispr {pack.term_count}-Term Industrial Dictionary</h1>
          <a
            className="btn btn-primary"
            href="/api/wispr/dictionary.json?download=true"
            download="wispr-bhaavbol-100.json"
            style={{ textDecoration: 'none' }}
          >
            <Download size={15} />
            <span>Export 100-Term Pack (.json)</span>
          </a>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 14 }}>
          {pack.comparisons.map((cmp) => (
            <button
              key={cmp.id}
              type="button"
              className={`mode-btn ${cmp.id === activeCompare.id ? 'is-active' : ''}`}
              onClick={() => setActiveCompareId(cmp.id)}
            >
              {cmp.scenario}
            </button>
          ))}
        </div>

        <div className="compare-grid">
          <div className="compare-box is-generic">
            <div style={{ fontWeight: 700, marginBottom: 6 }}>Generic ASR</div>
            <p className="tabular" style={{ margin: '0 0 10px', fontSize: 13 }}>
              &ldquo;{activeCompare.generic_asr}&rdquo;
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {activeCompare.spec_errors_generic.map((err) => (
                <span key={err} className="tag-chip is-danger">
                  {err}
                </span>
              ))}
            </div>
          </div>

          <div className="compare-box is-wispr">
            <div style={{ fontWeight: 700, marginBottom: 6, display: 'flex', alignItems: 'center', gap: 6 }}>
              <CheckCircle2 size={15} />
              <span>Wispr {pack.term_count}-Term Dictionary</span>
            </div>
            <p className="tabular" style={{ margin: '0 0 10px', fontSize: 13 }}>
              &ldquo;{activeCompare.wispr_dictionary}&rdquo;
            </p>
            <span className="tag-chip" style={{ background: 'rgba(255,255,255,0.72)', color: '#064e3b' }}>
              <Sparkles size={12} />
              <span>{activeCompare.accuracy_delta}</span>
            </span>
          </div>
        </div>
      </div>

      <div className="card-surface">
        <div className="section-header">
          <h2 className="section-title" style={{ fontSize: 16 }}>
            {visibleTerms.length} / {pack.term_count} Verified Terms
          </h2>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {categories.slice(0, 8).map((c) => (
              <button
                key={c}
                type="button"
                className={`mode-btn ${catFilter === c ? 'is-active' : ''}`}
                onClick={() => setCatFilter(c)}
              >
                {c}
              </button>
            ))}
          </div>
        </div>

        <div className="table-wrap" style={{ maxHeight: 340, overflowY: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Term</th>
                <th>Category</th>
                <th>Phonetic Context</th>
              </tr>
            </thead>
            <tbody>
              {visibleTerms.map((t, idx) => (
                <tr key={t.term}>
                  <td className="tabular">{idx + 1}</td>
                  <td style={{ fontWeight: 600 }}>{t.term}</td>
                  <td>
                    <span className="tag-chip">{t.category}</span>
                  </td>
                  <td className="section-desc">{t.spoken_hint}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
