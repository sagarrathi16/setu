import { Moon, ShieldCheck, Sun, Cpu } from 'lucide-react';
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
        <div>
          <div className="brand-title">BhaavBol</div>
          <div className="brand-subtitle">IndiaMART Inside-Sales RFQ &amp; Cost Vault Desk</div>
        </div>
      </div>

      <nav className="nav-segmented" aria-label="Primary workbench views">
        <button
          type="button"
          className={`nav-pill ${activeTab === 'quote' ? 'is-active' : ''}`}
          onClick={() => onTabChange('quote')}
        >
          Quote Desk
        </button>
        <button
          type="button"
          className={`nav-pill ${activeTab === 'vault' ? 'is-active' : ''}`}
          onClick={() => onTabChange('vault')}
        >
          Private Cost Vault
        </button>
        <button
          type="button"
          className={`nav-pill ${activeTab === 'wispr' ? 'is-active' : ''}`}
          onClick={() => onTabChange('wispr')}
        >
          Wispr 100-Term Pack
        </button>
      </nav>

      <div className="header-tools">
        <div
          className={`engine-badge ${isLocal ? 'is-local' : ''}`}
          title={status?.fallback_chain.join(' -> ') || 'Local Deterministic Engine'}
        >
          {isLocal ? <Cpu size={15} /> : <ShieldCheck size={15} />}
          <span>{status?.badge_text || 'Cloud ASR/LLM keys not set — Deterministic Local Engine Active'}</span>
        </div>

        <button
          type="button"
          className="icon-btn"
          onClick={onToggleTheme}
          aria-label={theme === 'light' ? 'Switch to Dark theme' : 'Switch to Light theme'}
          title={theme === 'light' ? 'Switch to Control Room Dark' : 'Switch to Foundry Daylight'}
        >
          {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
        </button>
      </div>
    </header>
  );
}
