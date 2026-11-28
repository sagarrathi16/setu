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
      setMicCap({ supported: false, reason: 'Microphone permission denied — Use text paste or bundled WAV clips below.' });
    }
  };

  const handleSampleTrigger = (fix: WavFixture) => {
    const url = `/api/fixtures/${fix.filename}`;
    setActiveWavUrl(url);
    if (audioRef.current) {
      audioRef.current.src = url;
      void audioRef.current.play().catch(() => {
        // Headless browsers without audio output skip playback cleanly without error
      });
    }
    onPlayAndParseFixture(fix);
  };

  return (
    <section className="hero-surface" aria-labelledby="composer-heading">
      <div className="section-header">
        <div>
          <h1 id="composer-heading" className="section-title">
            {mode === 'rfq' ? 'Wispr Quote Bar & Raw IndiaMART RFQ' : 'Spoken Cost Sheet Rate Update'}
          </h1>
          <p className="section-desc">
            {mode === 'rfq'
              ? 'Dictate via Wispr Flow or paste messy WhatsApp / IndiaMART BuyLead specs.'
              : 'Dictate or type volatile mill cost adjustments to unlock AMBER stale-rate locks.'}
          </p>
        </div>

        <div className="mode-toggle-row" role="group" aria-label="Command mode switcher">
          <button
            type="button"
            className={`mode-btn ${mode === 'rfq' ? 'is-active' : ''}`}
            onClick={() => onChangeMode('rfq')}
          >
            Quote RFQ
          </button>
          <button
            type="button"
            className={`mode-btn ${mode === 'rate' ? 'is-active' : ''}`}
            onClick={() => onChangeMode('rate')}
          >
            Update Cost Rate
          </button>
        </div>
      </div>

      {mode === 'rfq' && (
        <div className="composer-meta-row">
          <div>
            <label htmlFor="buyer-name-input" className="section-desc" style={{ display: 'block', marginBottom: 4 }}>
              Buyer / Company Name
            </label>
            <input
              id="buyer-name-input"
              className="field-input"
              value={buyerName}
              onChange={(e) => onChangeBuyer(e.target.value)}
              placeholder="e.g. Apex Pharma Machinery Pvt Ltd"
            />
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-end' }}>
            <button
              type="button"
              className="btn btn-outline"
              onClick={() =>
                onChangeText(
                  'SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive',
                )
              }
            >
              Load Self-Correction Sample
            </button>
          </div>
        </div>
      )}

      <label htmlFor="rfq-command-textarea" className="section-desc" style={{ display: 'block', marginBottom: 4 }}>
        {mode === 'rfq' ? 'Click here to dictate with Wispr Flow or paste BuyLead' : 'Cost Vault command syntax'}
      </label>
      <textarea
        id="rfq-command-textarea"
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
            ? 'Example: SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive'
            : 'Example: copper cable cost 805 kar do  OR  SS 304 rate update 255'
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
            <Sparkles size={16} />
            <span>{isBusy ? 'Calculating...' : 'Calculate Quote'}</span>
          </button>
        ) : (
          <button
            type="button"
            className="btn btn-primary"
            disabled={isBusy || rawText.trim().length < 3}
            onClick={onRunRateCommand}
          >
            <RefreshCw size={16} />
            <span>{isBusy ? 'Updating Vault...' : 'Apply Rate Update'}</span>
          </button>
        )}

        {micCap.supported ? (
          <button
            type="button"
            className={`btn ${isRecording ? 'btn-recording' : 'btn-tonal'}`}
            onClick={handleMicToggle}
          >
            {isRecording ? <Square size={15} /> : <Mic size={16} />}
            <span>{isRecording ? 'Stop & Send 16 kHz PCM' : 'Record Live Mic (16 kHz PCM)'}</span>
          </button>
        ) : (
          <button type="button" className="btn btn-outline" disabled aria-disabled="true" title={micCap.reason}>
            <MicOff size={15} />
            <span>Mic Unavailable on HTTP</span>
          </button>
        )}
      </div>

      {(!micCap.supported || micNotice) && (
        <div className="mic-fallback-note" role="status">
          <Volume2 size={16} style={{ flexShrink: 0 }} />
          <span>{micNotice || micCap.reason}</span>
        </div>
      )}

      {mode === 'rfq' && (
        <div className="sample-strip">
          <div className="sample-strip-label">
            3 Bundled Hinglish Industrial WAV Clips (Keyless 1-Click Test + Playback)
          </div>
          <div className="sample-grid">
            {fixtures.map((fix) => (
              <button
                key={fix.id}
                type="button"
                className="sample-chip"
                onClick={() => handleSampleTrigger(fix)}
              >
                <div className="sample-chip-title">
                  <Play size={14} />
                  <span>{fix.title}</span>
                </div>
                <div className="sample-chip-sub">{fix.expected_highlight}</div>
              </button>
            ))}
          </div>
          <audio
            ref={audioRef}
            controls
            src={activeWavUrl || undefined}
            style={{ width: '100%', marginTop: 10, display: activeWavUrl ? 'block' : 'none', height: 36 }}
          />
        </div>
      )}
    </section>
  );
}
