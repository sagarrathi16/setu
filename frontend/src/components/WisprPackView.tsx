import { CheckCircle2, Download, Laptop, Sparkles } from 'lucide-react';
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
        <div className="section-title">Loading Verified 100-Term Wispr Dictionary Pack...</div>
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
          <div>
            <h1 className="section-title">Desktop Wispr Flow Pro Integration &amp; 100-Term Dictionary</h1>
            <p className="section-desc">
              Built for 2–10 rep Windows inside-sales desks juggling IndiaMART, Excel sheets, and WhatsApp Web — avoiding mobile UPI Accessibility conflicts completely.
            </p>
          </div>
          <a
            className="btn btn-primary"
            href="/api/wispr/dictionary.json?download=true"
            download="wispr-bhaavbol-100.json"
            style={{ textDecoration: 'none' }}
          >
            <Download size={16} />
            <span>Export {pack.term_count}-Term Pack (.json)</span>
          </a>
        </div>

        <div className="section-header" style={{ marginTop: 14 }}>
          <h2 className="section-title" style={{ fontSize: 16 }}>
            Generic Browser Speech vs. Wispr {pack.term_count}-Term Industrial Dictionary
          </h2>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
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
        </div>

        <div className="compare-grid">
          <div className="compare-box is-generic">
            <div style={{ fontWeight: 700, marginBottom: 6 }}>Generic ASR Output (Without Dictionary)</div>
            <p className="tabular" style={{ margin: '0 0 10px', fontSize: 13.5 }}>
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
              <CheckCircle2 size={16} />
              <span>Wispr Flow + BhaavBol 100-Term Pack</span>
            </div>
            <p className="tabular" style={{ margin: '0 0 10px', fontSize: 13.5 }}>
              &ldquo;{activeCompare.wispr_dictionary}&rdquo;
            </p>
            <span className="tag-chip" style={{ background: 'rgba(255,255,255,0.7)', color: '#064e3b' }}>
              <Sparkles size={12} />
              <span>{activeCompare.accuracy_delta}</span>
            </span>
          </div>
        </div>
      </div>

      <div className="card-surface">
        <div className="section-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Laptop size={18} />
            <h2 className="section-title">Wispr Command Mode Snippets</h2>
          </div>
        </div>
        <div className="sample-grid">
          {pack.command_snippets.map((sn) => (
            <div key={sn.trigger} className="compare-box">
              <div style={{ fontWeight: 700, marginBottom: 4 }}>
                <code className="tabular">{sn.trigger}</code> — {sn.title}
              </div>
              <div className="section-desc">{sn.prompt}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="card-surface">
        <div className="section-header">
          <h2 className="section-title">Verified Dictionary Terms ({visibleTerms.length} of {pack.term_count})</h2>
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
                <th>Dictionary Term (&lt;= 60 chars)</th>
                <th>Category</th>
                <th>Spoken Phonetic Context</th>
              </tr>
            </thead>
            <tbody>
              {visibleTerms.map((t, idx) => (
                <tr key={t.term}>
                  <td className="tabular">{idx + 1}</td>
                  <td style={{ fontWeight: 700 }}>{t.term}</td>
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
