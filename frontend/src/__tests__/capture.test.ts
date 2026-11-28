import { describe, expect, it } from 'vitest';
import {
  canRecordLiveAudio,
  downsampleFloat32ToInt16PCM,
  encodeWavPcm16,
  prepareFloat32ForSpeech,
} from '../audio/capture';

describe('AudioWorklet Safety & 16 kHz Downsampler', () => {
  it('blocks mic gracefully without throwing when isSecureContext is false', () => {
    const fakeWin = { isSecureContext: false } as unknown as Window;
    const res = canRecordLiveAudio(fakeWin);
    expect(res.supported).toBe(false);
    expect(res.reason).toContain('non-HTTPS remote IP');
  });

  it('blocks mic gracefully when navigator.mediaDevices is undefined', () => {
    const fakeWin = { isSecureContext: true } as unknown as Window;
    const originalNav = globalThis.navigator;
    Object.defineProperty(globalThis, 'navigator', {
      value: {},
      configurable: true,
    });
    const res = canRecordLiveAudio(fakeWin);
    expect(res.supported).toBe(false);
    Object.defineProperty(globalThis, 'navigator', {
      value: originalNav,
      configurable: true,
    });
  });

  it('downsamples 48 kHz Float32Array cleanly to 16 kHz Int16 PCM WAV', () => {
    // 0.1s @ 48000 Hz = 4800 Float32 samples -> should yield 1600 Int16 samples
    const input = new Float32Array(4800);
    for (let i = 0; i < input.length; i += 1) {
      input[i] = Math.sin((2 * Math.PI * 440 * i) / 48000) * 0.5;
    }
    const pcm = downsampleFloat32ToInt16PCM(input, 48000, 16000);
    expect(pcm.length).toBe(1600);
    expect(Math.max(...pcm)).toBeGreaterThan(10000);

    const wav = encodeWavPcm16(pcm, 16000);
    expect(wav.type).toBe('audio/wav');
    expect(wav.size).toBe(44 + 1600 * 2);
  });

  it('flags muted silence and boosts quiet speech without clipping', () => {
    const muted = new Float32Array(16000); // 1s zeros
    const mutedRes = prepareFloat32ForSpeech(muted, 16000);
    expect(mutedRes.isLikelySilent).toBe(true);

    // 1.2s total: 0.4s silence + 0.4s quiet sine + 0.4s silence
    const quiet = new Float32Array(19200);
    for (let i = 6400; i < 12800; i += 1) {
      quiet[i] = Math.sin((2 * Math.PI * 300 * i) / 16000) * 0.08;
    }
    const boosted = prepareFloat32ForSpeech(quiet, 16000);
    expect(boosted.isLikelySilent).toBe(false);
    expect(boosted.peak).toBeGreaterThan(0.5);
    expect(boosted.cleaned.length).toBeLessThan(quiet.length);
  });
});
