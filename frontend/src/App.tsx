import { useEffect, useState } from 'react';
import {
  dispatchQuote,
  evaluateQuote,
  fetchFixtures,
  fetchStatus,
  sendRateCommand,
  transcribeFixtureOrAudio,
  updateSkuRate,
} from './api/client';
import { BuyerPublicSheet } from './components/BuyerPublicSheet';
import { CostVaultView } from './components/CostVaultView';
import { DeskPrivatePanel } from './components/DeskPrivatePanel';
import { QuoteComposer } from './components/QuoteComposer';
import { TopBar } from './components/TopBar';
import { WisprPackView } from './components/WisprPackView';
import type {
  DeskTab,
  DispatchQuoteResponse,
  EvaluateQuoteResponse,
  RuntimeStatus,
  ThemeMode,
  WavFixture,
} from './types';

const INITIAL_SAMPLE =
  'SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive';

const PROVIDER_DISPLAY_NAMES: Record<string, string> = {
  sarvam_saaras_v4: 'Sarvam Hindi+English',
  groq_whisper_large_v3_turbo: 'Whisper (Groq)',
  deepgram_nova_3: 'Deepgram Nova-3',
};

export function App() {
  const [theme, setTheme] = useState<ThemeMode>('light');
  const [activeTab, setActiveTab] = useState<DeskTab>('quote');
  const [composerMode, setComposerMode] = useState<'rfq' | 'rate'>('rfq');
  const [rawText, setRawText] = useState(INITIAL_SAMPLE);
  const [buyerName, setBuyerName] = useState('Apex Pharma Machinery Pvt Ltd');

  const [status, setStatus] = useState<RuntimeStatus | null>(null);
  const [fixtures, setFixtures] = useState<WavFixture[]>([]);
  const [evaluation, setEvaluation] = useState<EvaluateQuoteResponse | null>(null);
  const [dispatchedData, setDispatchedData] = useState<DispatchQuoteResponse | null>(null);
  const [isBusy, setIsBusy] = useState(false);
  const [micNotice, setMicNotice] = useState<string | null>(null);
  const [activeProviderKey, setActiveProviderKey] = useState<string | null>(null);
  const [bannerMsg, setBannerMsg] = useState<string | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const refreshStatus = async () => {
    try {
      const st = await fetchStatus();
      setStatus(st);
    } catch {
      // Keep UI responsive even during startup race
    }
  };

  useEffect(() => {
    void refreshStatus();
    void fetchFixtures().then(setFixtures).catch(() => {});
    // Evaluate initial landing RFQ automatically so the workbench greets users with real math immediately
    void handleEvaluate(INITIAL_SAMPLE, 'wispr_bar');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const formatApiError = (err: unknown, fallback: string) => {
    if (err instanceof TypeError && /fetch/i.test(err.message)) {
      return 'Backend connection lost — ensure BhaavBol is running on http://localhost:3000.';
    }
    return err instanceof Error ? err.message : fallback;
  };

  const handleEvaluate = async (
    overrideText?: string,
    sourceChannel: 'wispr_bar' | 'whatsapp_paste' | 'indiamart_paste' | 'wav_fixture' | 'live_mic' = 'wispr_bar',
  ) => {
    const textToRun = (overrideText ?? rawText).trim();
    if (textToRun.length < 2) return;
    setIsBusy(true);
    setDispatchedData(null);
    setBannerMsg(null);
    try {
      const res = await evaluateQuote({
        raw_text: textToRun,
        buyer_name: buyerName || 'Prospective Buyer',
        source_channel: sourceChannel,
      });
      setEvaluation(res);
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Evaluation failed'));
    } finally {
      setIsBusy(false);
    }
  };

  const handleRunRateCommand = async () => {
    if (rawText.trim().length < 3) return;
    setIsBusy(true);
    setBannerMsg(null);
    try {
      const res = await sendRateCommand(rawText);
      setBannerMsg(`Updated ${res.updated_count} SKU rates & cleared staleness locks.`);
      await refreshStatus();
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Rate command failed'));
    } finally {
      setIsBusy(false);
    }
  };

  const handlePlayAndParseFixture = async (fix: WavFixture) => {
    setIsBusy(true);
    setMicNotice(null);
    setActiveProviderKey(null);
    setBannerMsg(null);
    try {
      const asr = await transcribeFixtureOrAudio({ fixtureId: fix.id });
      const transcript = asr.transcript || fix.transcript;
      setRawText(transcript);
      if (asr.notice) setMicNotice(asr.notice);
      await handleEvaluate(transcript, 'wav_fixture');
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Sample audio parse failed'));
    } finally {
      setIsBusy(false);
    }
  };

  const handleLiveMicAudio = async (
    wavBlob: Blob,
    provider: 'auto' | 'sarvam' | 'groq' | 'deepgram' = 'auto',
  ) => {
    setIsBusy(true);
    setBannerMsg(null);
    try {
      const asr = await transcribeFixtureOrAudio({ wavBlob, filename: 'live_mic.wav', provider });
      if (asr.ok && asr.transcript) {
        const prettyProvider = PROVIDER_DISPLAY_NAMES[asr.provider_used] || asr.provider_used;
        setRawText(asr.transcript);
        setActiveProviderKey(asr.provider_key || null);
        setMicNotice(
          asr.rescued_by_fallback
            ? `Heard via ${prettyProvider} (auto-rescued)`
            : `Heard via ${prettyProvider}`,
        );
        if (composerMode === 'rfq') {
          await handleEvaluate(asr.transcript, 'live_mic');
        }
      } else {
        setActiveProviderKey(null);
        setMicNotice(asr.notice || 'Cloud ASR key not set — paste text or use bundled WAV clips.');
      }
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Audio upload failed'));
    } finally {
      setIsBusy(false);
    }
  };

  const configuredProviders = (['sarvam', 'groq', 'deepgram'] as const).filter(
    (k) => status?.providers?.[k]?.configured,
  );

  const handleQuickFixRate = async (skuId: number, newCost: number) => {
    setIsBusy(true);
    setBannerMsg(null);
    try {
      await updateSkuRate(skuId, newCost);
      await refreshStatus();
      await handleEvaluate(rawText, 'wispr_bar');
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Rate update failed'));
    } finally {
      setIsBusy(false);
    }
  };

  const handleDispatch = async () => {
    if (!evaluation) return;
    setIsBusy(true);
    setBannerMsg(null);
    try {
      const res = await dispatchQuote(evaluation.quote_id, evaluation.desk_private.override_approved);
      if (res.ok) {
        setDispatchedData(res.data);
      } else {
        setBannerMsg(res.conflict.message);
      }
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Dispatch failed'));
    } finally {
      setIsBusy(false);
    }
  };

  const handleOverrideUnlock = async (note: string) => {
    if (!evaluation) return;
    setIsBusy(true);
    setBannerMsg(null);
    try {
      const res = await dispatchQuote(evaluation.quote_id, true, note);
      if (res.ok) {
        setDispatchedData(res.data);
        setEvaluation((prev) =>
          prev
            ? {
                ...prev,
                desk_private: { ...prev.desk_private, override_approved: true, override_note: note, dispatched: true },
              }
            : null,
        );
      }
    } catch (err) {
      setBannerMsg(formatApiError(err, 'Override unlock failed'));
    } finally {
      setIsBusy(false);
    }
  };

  return (
    <div className="app-shell">
      <TopBar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        theme={theme}
        onToggleTheme={() => setTheme((t) => (t === 'light' ? 'dark' : 'light'))}
        status={status}
      />

      {bannerMsg && (
        <div
          role="status"
          style={{
            marginBottom: 14,
            padding: '10px 16px',
            borderRadius: 14,
            background: 'var(--md-primary-container)',
            color: 'var(--md-on-primary-container)',
            fontSize: 13.5,
            fontWeight: 600,
          }}
        >
          {bannerMsg}
        </div>
      )}

      {activeTab === 'quote' && (
        <main className="desk-grid">
          <div className="stack-col">
            <QuoteComposer
              rawText={rawText}
              onChangeText={setRawText}
              buyerName={buyerName}
              onChangeBuyer={setBuyerName}
              mode={composerMode}
              onChangeMode={setComposerMode}
              isBusy={isBusy}
              onEvaluate={handleEvaluate}
              onRunRateCommand={handleRunRateCommand}
              fixtures={fixtures}
              onPlayAndParseFixture={handlePlayAndParseFixture}
              onLiveMicAudio={handleLiveMicAudio}
              micNotice={micNotice}
              activeProviderKey={activeProviderKey}
              configuredProviders={configuredProviders}
              isKeyless={status?.mode === 'local_deterministic'}
            />

            <DeskPrivatePanel
              quote={evaluation?.desk_private || null}
              onQuickFixRate={handleQuickFixRate}
              onOverrideUnlock={handleOverrideUnlock}
              isBusy={isBusy}
            />
          </div>

          <BuyerPublicSheet
            buyerQuote={evaluation?.buyer_public || null}
            guardStatus={evaluation?.guard_status || null}
            overrideApproved={evaluation?.desk_private.override_approved || false}
            dispatchedData={dispatchedData}
            isBusy={isBusy}
            onDispatch={handleDispatch}
          />
        </main>
      )}

      {activeTab === 'vault' && (
        <main>
          <CostVaultView onVaultChanged={() => void refreshStatus()} />
        </main>
      )}

      {activeTab === 'wispr' && (
        <main>
          <WisprPackView />
        </main>
      )}
    </div>
  );
}

export default App;
