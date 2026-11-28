import { Cpu, Moon, ShieldCheck, Sun } from 'lucide-react';
import type { DeskTab, RuntimeStatus, ThemeMode } from '../types';

interface TopBarProps {
  activeTab: DeskTab;
  onTabChange: (tab: DeskTab) => void;
  theme: ThemeMode;
  onToggleTheme: () => void;
  status: RuntimeStatus | null;
}

export function TopBar({ activeTab, onTabChange, theme, onToggleTheme, status }: TopBarProps) {
  const isLocal = !status || status.mode === 'local_deterministic';

  return (
    <header className="topbar">
      <div className="brand-lockup">
        <div className="brand-mark" aria-hidden="true">
          B
        </div>
        <div className="brand-title">BhaavBol</div>
      </div>

      <nav className="nav-segmented" aria-label="Primary workbench views">
        <button
          type="button"
          className={`nav-pill ${activeTab === 'quote' ? 'is-active' : ''}`}
          onClick={() => onTabChange('quote')}
        >
          Quotes
        </button>
        <button
          type="button"
          className={`nav-pill ${activeTab === 'vault' ? 'is-active' : ''}`}
          onClick={() => onTabChange('vault')}
        >
          Rate List
        </button>
        <button
          type="button"
          className={`nav-pill ${activeTab === 'wispr' ? 'is-active' : ''}`}
          onClick={() => onTabChange('wispr')}
        >
          Voice Pack
        </button>
      </nav>

      <div className="header-tools">
        <div
          className={`engine-badge ${isLocal ? 'is-local' : ''}`}
          title={status?.fallback_chain.join(' -> ') || 'Local Deterministic Engine'}
        >
          {isLocal ? <Cpu size={14} /> : <ShieldCheck size={14} />}
          <span>{isLocal ? (status?.badge_text || 'Cloud ASR/LLM keys not set — Deterministic Local Engine Active') : 'Voice AI Ready'}</span>
        </div>

        <button
          type="button"
          className="icon-btn"
          onClick={onToggleTheme}
          aria-label={theme === 'light' ? 'Switch to Dark theme' : 'Switch to Light theme'}
          title={theme === 'light' ? 'Dark theme' : 'Light theme'}
        >
          {theme === 'light' ? <Moon size={17} /> : <Sun size={17} />}
        </button>
      </div>
    </header>
  );
}
