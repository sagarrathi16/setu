import { describe, expect, it } from 'vitest';
import {
  canRecordLiveAudio,
  downsampleFloat32ToInt16PCM,
  encodeWavPcm16,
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
});
