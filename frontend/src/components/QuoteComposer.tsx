import { Mic, MicOff, Play, RefreshCw, Sparkles, Square, Volume2 } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { canRecordLiveAudio, startLiveMicRecorder, type ActiveRecorder } from '../audio/capture';
import type { WavFixture } from '../types';

interface QuoteComposerProps {
  rawText: string;
  onChangeText: (text: string) => void;
  buyerName: string;
  onChangeBuyer: (name: string) => void;
  mode: 'rfq' | 'rate';
  onChangeMode: (mode: 'rfq' | 'rate') => void;
  isBusy: boolean;
  onEvaluate: (overrideText?: string, sourceChannel?: 'wispr_bar' | 'whatsapp_paste' | 'wav_fixture' | 'live_mic') => void;
  onRunRateCommand: () => void;
  fixtures: WavFixture[];
  onPlayAndParseFixture: (fixture: WavFixture) => void;
  onLiveMicAudio: (wavBlob: Blob, provider?: 'auto' | 'sarvam' | 'groq' | 'deepgram') => void;
  micNotice: string | null;
  activeProviderKey?: string | null;
  configuredProviders?: ReadonlyArray<'sarvam' | 'groq' | 'deepgram'>;
  isKeyless?: boolean;
}

const SHORT_CLIP_LABELS: Record<string, string> = {
  rfq_ss304_bhiwandi: 'SS 304 · 800m',
  rfq_copper_stale_margin: 'Copper Cable',
  rfq_flanges_moq_margin: 'Pipe + Flange',
};

const RETRY_LABELS: Record<'sarvam' | 'groq' | 'deepgram', string> = {
  sarvam: 'Try Sarvam',
  groq: 'Try Whisper',
  deepgram: 'Try Deepgram',
};

export function QuoteComposer({
  rawText,
  onChangeText,
  buyerName,
  onChangeBuyer,
  mode,
  onChangeMode,
  isBusy,
  onEvaluate,
  onRunRateCommand,
  fixtures,
  onPlayAndParseFixture,
  onLiveMicAudio,
  micNotice,
  activeProviderKey = null,
  configuredProviders = [],
  isKeyless = false,
}: QuoteComposerProps) {
  const [micCap, setMicCap] = useState(() => canRecordLiveAudio());
  const [isRecording, setIsRecording] = useState(false);
  const [micLevel, setMicLevel] = useState(0);
  const [localMicWarning, setLocalMicWarning] = useState<string | null>(null);
  const [activeWavUrl, setActiveWavUrl] = useState<string | null>(null);
  const recorderRef = useRef<ActiveRecorder | null>(null);
  const recordedBlobRef = useRef<Blob | null>(null);
  const recordedObjectUrlRef = useRef<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    setMicCap(canRecordLiveAudio());
    return () => {
      if (recorderRef.current) {
        void recorderRef.current.cancel();
      }
      if (recordedObjectUrlRef.current) {
        URL.revokeObjectURL(recordedObjectUrlRef.current);
      }
    };
  }, []);

  const handleMicToggle = async () => {
    if (isRecording && recorderRef.current) {
      setIsRecording(false);
      setMicLevel(0);
      const recorder = recorderRef.current;
      recorderRef.current = null;
      const result = await recorder.stop();
      if (recordedObjectUrlRef.current) {
        URL.revokeObjectURL(recordedObjectUrlRef.current);
      }
      const nextUrl = URL.createObjectURL(result.wavBlob);
      recordedObjectUrlRef.current = nextUrl;
      recordedBlobRef.current = result.wavBlob;
      setActiveWavUrl(nextUrl);

      if (result.durationMs < 350 || result.isLikelySilent) {
        setLocalMicWarning('No clear voice detected — check your microphone input and speak closer.');
        return;
      }
      setLocalMicWarning(null);
      onLiveMicAudio(result.wavBlob, 'auto');
      return;
    }
    if (isKeyless) {
      setLocalMicWarning(
        'Live mic denied — API key not set. Use Wispr Flow, paste text, or play Samples.',
      );
      return;
    }
    try {
      setLocalMicWarning(null);
      const rec = await startLiveMicRecorder({
        onLevel: (lvl) => setMicLevel(lvl),
      });
      recorderRef.current = rec;
      setIsRecording(true);
    } catch {
      setIsRecording(false);
      setMicLevel(0);
      setMicCap({ supported: false, reason: 'Mic denied — type text or play a sample clip.' });
    }
  };

  const handleSampleTrigger = (fix: WavFixture) => {
    recordedBlobRef.current = null;
    setLocalMicWarning(null);
    const url = `/api/fixtures/${fix.filename}`;
    setActiveWavUrl(url);
    if (audioRef.current) {
      audioRef.current.src = url;
      audioRef.current.load();
      void audioRef.current.play().catch(() => {});
    }
    onPlayAndParseFixture(fix);
  };

  const retryProviders =
    !localMicWarning && recordedBlobRef.current
      ? configuredProviders.filter((p) => p !== activeProviderKey)
      : [];

  return (
    <section className="hero-surface" aria-labelledby="composer-heading">
      <div className="section-header">
        <h1 id="composer-heading" className="section-title">
          {mode === 'rfq' ? 'New Quote' : 'Update Rate'}
        </h1>

        <div className="mode-toggle-row" role="group" aria-label="Command mode switcher">
          <button
            type="button"
            className={`mode-btn ${mode === 'rfq' ? 'is-active' : ''}`}
            onClick={() => onChangeMode('rfq')}
          >
            New Quote
          </button>
          <button
            type="button"
            className={`mode-btn ${mode === 'rate' ? 'is-active' : ''}`}
            onClick={() => onChangeMode('rate')}
          >
            Update Rate
          </button>
        </div>
      </div>

      {mode === 'rfq' && (
        <div style={{ marginBottom: 10 }}>
          <input
            id="buyer-name-input"
            aria-label="Customer name"
            className="field-input"
            value={buyerName}
            onChange={(e) => onChangeBuyer(e.target.value)}
            placeholder="Customer name"
          />
        </div>
      )}

      <textarea
        id="rfq-command-textarea"
        aria-label={mode === 'rfq' ? 'Speak or paste WhatsApp RFQ message' : 'Type rate update'}
        className="rfq-textarea"
        value={rawText}
        onChange={(e) => onChangeText(e.target.value)}
        onKeyDown={(e) => {
          if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            if (mode === 'rfq') onEvaluate();
            else onRunRateCommand();
          }
        }}
        placeholder={
          mode === 'rfq'
            ? 'Click here to dictate via Wispr Flow, tap Speak, or paste WhatsApp RFQ...'
            : 'Example: copper cable cost 805 kar do'
        }
      />

      <div className="action-dock">
        {mode === 'rfq' ? (
          <button
            type="button"
            className="btn btn-primary"
            disabled={isBusy || rawText.trim().length < 2}
            onClick={() => onEvaluate(undefined, 'wispr_bar')}
          >
            <Sparkles size={15} />
            <span>{isBusy ? 'Working...' : 'Get Quote'}</span>
          </button>
        ) : (
          <button
            type="button"
            className="btn btn-primary"
            disabled={isBusy || rawText.trim().length < 3}
            onClick={onRunRateCommand}
          >
            <RefreshCw size={15} />
            <span>{isBusy ? 'Saving...' : 'Save Rate'}</span>
          </button>
        )}

        {micCap.supported ? (
          <>
            <button
              type="button"
              className={`btn ${isKeyless ? 'btn-mic-denied' : isRecording ? 'btn-recording' : 'btn-tonal'}`}
              disabled={isKeyless}
              title={isKeyless ? 'API key not set' : 'Record voice inquiry'}
              onClick={handleMicToggle}
            >
              {isKeyless ? <MicOff size={14} /> : isRecording ? <Square size={14} /> : <Mic size={15} />}
              <span>{isRecording ? 'Stop' : 'Speak'}</span>
            </button>
            {isRecording && (
              <span className="mic-live-meter" role="status" aria-label="Listening to microphone">
                <span className="mic-live-dot" />
                <span>Listening</span>
                <span className="mic-level-track" aria-hidden="true">
                  <span
                    className="mic-level-fill"
                    style={{ width: `${Math.max(14, Math.round(micLevel * 100))}%` }}
                  />
                </span>
              </span>
            )}
          </>
        ) : (
          <button type="button" className="btn btn-outline" disabled aria-disabled="true" title={micCap.reason}>
            <MicOff size={14} />
            <span>Mic Off (HTTP)</span>
          </button>
        )}
      </div>

      {mode === 'rfq' && fixtures.length > 0 && (
        <div className="action-dock" style={{ marginTop: 10 }}>
          <span className="section-desc" style={{ marginRight: 2 }}>
            Samples:
          </span>
          {fixtures.map((fix) => (
            <button
              key={fix.id}
              type="button"
              className="btn btn-outline btn-clip"
              title={fix.expected_highlight}
              onClick={() => handleSampleTrigger(fix)}
            >
              <Play size={12} />
              <span>{SHORT_CLIP_LABELS[fix.id] || fix.title}</span>
            </button>
          ))}
        </div>
      )}

      {(!micCap.supported || localMicWarning || micNotice || isKeyless) && (
        <div
          className={`mic-fallback-note ${localMicWarning || (isKeyless && !micNotice) ? 'is-error' : ''}`}
          role="status"
        >
          <Volume2 size={14} style={{ flexShrink: 0 }} />
          <span style={{ flex: 1 }}>
            {localMicWarning ||
              micNotice ||
              (!micCap.supported
                ? micCap.reason
                : 'Live mic denied — API key not set. Use Wispr Flow, paste text, or play Samples.')}
          </span>
          {retryProviders.length > 0 && (
            <span className="mic-retry-row">
              {retryProviders.map((prov) => (
                <button
                  key={prov}
                  type="button"
                  className="mic-retry-pill"
                  disabled={isBusy}
                  onClick={() => {
                    if (recordedBlobRef.current) {
                      onLiveMicAudio(recordedBlobRef.current, prov);
                    }
                  }}
                >
                  {RETRY_LABELS[prov]}
                </button>
              ))}
            </span>
          )}
        </div>
      )}

      <audio
        ref={audioRef}
        controls
        src={activeWavUrl || undefined}
        style={{ width: '100%', marginTop: 12, height: 34, display: mode === 'rfq' && activeWavUrl ? 'block' : 'none' }}
      />
    </section>
  );
}
