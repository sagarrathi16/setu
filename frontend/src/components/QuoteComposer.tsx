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
  onLiveMicAudio: (wavBlob: Blob) => void;
  micNotice: string | null;
}

const SHORT_CLIP_LABELS: Record<string, string> = {
  rfq_ss304_bhiwandi: 'SS 304 · 800m Bhiwandi',
  rfq_copper_stale_margin: 'Copper · Stale Rate',
  rfq_flanges_moq_margin: 'Flange · MOQ Lock',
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
}: QuoteComposerProps) {
  const [micCap, setMicCap] = useState(() => canRecordLiveAudio());
  const [isRecording, setIsRecording] = useState(false);
  const [activeWavUrl, setActiveWavUrl] = useState<string | null>(null);
  const recorderRef = useRef<ActiveRecorder | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    setMicCap(canRecordLiveAudio());
    return () => {
      if (recorderRef.current) {
        void recorderRef.current.cancel();
      }
    };
  }, []);

  const handleMicToggle = async () => {
    if (isRecording && recorderRef.current) {
      setIsRecording(false);
      const recorder = recorderRef.current;
      recorderRef.current = null;
      const wavBlob = await recorder.stop();
      onLiveMicAudio(wavBlob);
      return;
    }
    try {
      const rec = await startLiveMicRecorder();
      recorderRef.current = rec;
      setIsRecording(true);
    } catch {
      setIsRecording(false);
      setMicCap({ supported: false, reason: 'Mic denied — paste text or use WAV samples.' });
    }
  };

  const handleSampleTrigger = (fix: WavFixture) => {
    const url = `/api/fixtures/${fix.filename}`;
    setActiveWavUrl(url);
    if (audioRef.current) {
      audioRef.current.src = url;
      audioRef.current.load();
      void audioRef.current.play().catch(() => {});
    }
    onPlayAndParseFixture(fix);
  };

  return (
    <section className="hero-surface" aria-labelledby="composer-heading">
      <div className="section-header">
        <h1 id="composer-heading" className="section-title">
          {mode === 'rfq' ? 'Quote Bar' : 'Cost Rate Command'}
        </h1>

        <div className="mode-toggle-row" role="group" aria-label="Command mode switcher">
          <button
            type="button"
            className={`mode-btn ${mode === 'rfq' ? 'is-active' : ''}`}
            onClick={() => onChangeMode('rfq')}
          >
            RFQ
          </button>
          <button
            type="button"
            className={`mode-btn ${mode === 'rate' ? 'is-active' : ''}`}
            onClick={() => onChangeMode('rate')}
          >
            Cost Rate
          </button>
        </div>
      </div>

      {mode === 'rfq' && (
        <div className="composer-meta-row" style={{ gridTemplateColumns: '1fr' }}>
          <input
            id="buyer-name-input"
            aria-label="Buyer or Company Name"
            className="field-input"
            value={buyerName}
            onChange={(e) => onChangeBuyer(e.target.value)}
            placeholder="Buyer / Company Name"
          />
        </div>
      )}

      <textarea
        id="rfq-command-textarea"
        aria-label={mode === 'rfq' ? 'Wispr Quote Bar or raw IndiaMART RFQ' : 'Cost Vault command syntax'}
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
            ? 'Dictate via Wispr Flow or paste RFQ (e.g. SS 304 pipe 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi, GST incl.)'
            : 'copper cable cost 805 kar do  ·  SS 304 rate update 255'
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
            <span>{isBusy ? 'Calculating...' : 'Calculate Quote'}</span>
          </button>
        ) : (
          <button
            type="button"
            className="btn btn-primary"
            disabled={isBusy || rawText.trim().length < 3}
            onClick={onRunRateCommand}
          >
            <RefreshCw size={15} />
            <span>{isBusy ? 'Updating...' : 'Apply Rate'}</span>
          </button>
        )}

        {micCap.supported ? (
          <button
            type="button"
            className={`btn ${isRecording ? 'btn-recording' : 'btn-tonal'}`}
            onClick={handleMicToggle}
          >
            {isRecording ? <Square size={14} /> : <Mic size={15} />}
            <span>{isRecording ? 'Stop Mic' : 'Voice Mic'}</span>
          </button>
        ) : (
          <button type="button" className="btn btn-outline" disabled aria-disabled="true" title={micCap.reason}>
            <MicOff size={14} />
            <span>Mic Unavailable on HTTP</span>
          </button>
        )}
      </div>

      {mode === 'rfq' && fixtures.length > 0 && (
        <div className="action-dock" style={{ marginTop: 10 }}>
          {fixtures.map((fix) => (
            <button
              key={fix.id}
              type="button"
              className="btn btn-outline btn-clip"
              title={fix.expected_highlight}
              onClick={() => handleSampleTrigger(fix)}
            >
              <Play size={13} />
              <span>{SHORT_CLIP_LABELS[fix.id] || fix.title}</span>
            </button>
          ))}
        </div>
      )}

      {(!micCap.supported || micNotice) && (
        <div className="mic-fallback-note" role="status">
          <Volume2 size={14} style={{ flexShrink: 0 }} />
          <span>{micNotice || micCap.reason}</span>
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
