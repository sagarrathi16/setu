/**
 * Secure-Context Guarded AudioWorklet Capture + Explicit Float32 -> 16 kHz Int16 PCM Downsampler.
 * Strictly zero browser Speech API dependency and zero uncaught errors on HTTP remote origins.
 */

export interface MicCapabilityCheck {
  supported: boolean;
  reason?: string;
}

export interface RecordedAudioResult {
  wavBlob: Blob;
  durationMs: number;
  rms: number;
  peak: number;
  isLikelySilent: boolean;
}

export interface StartRecorderOptions {
  onLevel?: (level01: number) => void;
}

export function canRecordLiveAudio(win: Window = window): MicCapabilityCheck {
  if (!win.isSecureContext) {
    return {
      supported: false,
      reason: 'Browser mic blocked on non-HTTPS remote IP — Use Wispr Bar, Paste RFQ, or bundled WAV clips below.',
    };
  }
  if (typeof navigator === 'undefined' || !navigator.mediaDevices || typeof navigator.mediaDevices.getUserMedia !== 'function') {
    return {
      supported: false,
      reason: 'navigator.mediaDevices unavailable — Use Wispr Bar, Paste RFQ, or bundled WAV clips below.',
    };
  }
  if (typeof AudioWorkletNode === 'undefined' || typeof AudioContext === 'undefined') {
    return {
      supported: false,
      reason: 'AudioWorklet unavailable in this browser — Use text paste or bundled WAV clips.',
    };
  }
  return { supported: true };
}

/**
 * Explicitly downsample native hardware Float32Array (e.g. 44.1 / 48 kHz) to 16 kHz Int16 PCM.
 */
export function downsampleFloat32ToInt16PCM(
  input: Float32Array,
  sourceSampleRate: number,
  targetSampleRate = 16000,
): Int16Array {
  if (input.length === 0) return new Int16Array(0);
  if (sourceSampleRate <= targetSampleRate) {
    const direct = new Int16Array(input.length);
    for (let i = 0; i < input.length; i += 1) {
      const clamped = Math.max(-1, Math.min(1, input[i]));
      direct[i] = clamped < 0 ? Math.round(clamped * 0x8000) : Math.round(clamped * 0x7fff);
    }
    return direct;
  }

  const ratio = sourceSampleRate / targetSampleRate;
  const outputLength = Math.floor(input.length / ratio);
  const result = new Int16Array(outputLength);

  let offsetResult = 0;
  let offsetBuffer = 0;
  while (offsetResult < outputLength) {
    const nextOffsetBuffer = Math.min(input.length, Math.round((offsetResult + 1) * ratio));
    let accum = 0;
    let count = 0;
    for (let i = offsetBuffer; i < nextOffsetBuffer; i += 1) {
      accum += input[i];
      count += 1;
    }
    const sample = count > 0 ? accum / count : 0;
    const clamped = Math.max(-1, Math.min(1, sample));
    result[offsetResult] = clamped < 0 ? Math.round(clamped * 0x8000) : Math.round(clamped * 0x7fff);
    offsetResult += 1;
    offsetBuffer = nextOffsetBuffer;
  }
  return result;
}

export function encodeWavPcm16(samples: Int16Array, sampleRate = 16000): Blob {
  const byteLength = samples.length * 2;
  const buffer = new ArrayBuffer(44 + byteLength);
  const view = new DataView(buffer);

  const writeString = (offset: number, str: string) => {
    for (let i = 0; i < str.length; i += 1) {
      view.setUint8(offset + i, str.charCodeAt(i));
    }
  };

  writeString(0, 'RIFF');
  view.setUint32(4, 36 + byteLength, true);
  writeString(8, 'WAVE');
  writeString(12, 'fmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // Mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeString(36, 'data');
  view.setUint32(40, byteLength, true);

  let offset = 44;
  for (let i = 0; i < samples.length; i += 1) {
    view.setInt16(offset, samples[i], true);
    offset += 2;
  }

  return new Blob([view], { type: 'audio/wav' });
}

export function prepareFloat32ForSpeech(
  input: Float32Array,
  sampleRate: number,
): { cleaned: Float32Array; rms: number; peak: number; isLikelySilent: boolean } {
  if (input.length === 0) {
    return { cleaned: input, rms: 0, peak: 0, isLikelySilent: true };
  }

  let sum = 0;
  for (let i = 0; i < input.length; i += 1) {
    sum += input[i];
  }
  const mean = sum / input.length;

  const dcClean = new Float32Array(input.length);
  let sumSq = 0;
  let peak = 0;
  for (let i = 0; i < input.length; i += 1) {
    const v = input[i] - mean;
    dcClean[i] = v;
    sumSq += v * v;
    const absV = Math.abs(v);
    if (absV > peak) peak = absV;
  }
  const rms = Math.sqrt(sumSq / input.length);

  if (peak < 0.004 || rms < 0.0007) {
    return { cleaned: dcClean, rms, peak, isLikelySilent: true };
  }

  const gate = Math.max(0.007, peak * 0.05);
  let firstActive = -1;
  let lastActive = -1;
  for (let i = 0; i < dcClean.length; i += 1) {
    if (Math.abs(dcClean[i]) >= gate) {
      if (firstActive === -1) firstActive = i;
      lastActive = i;
    }
  }

  const padSamples = Math.round(sampleRate * 0.22);
  let trimmed = dcClean;
  if (firstActive !== -1 && lastActive > firstActive) {
    const start = Math.max(0, firstActive - padSamples);
    const end = Math.min(dcClean.length, lastActive + padSamples);
    if (end - start >= Math.round(sampleRate * 0.25)) {
      trimmed = dcClean.subarray(start, end);
    }
  }

  const gain = peak < 0.55 ? Math.min(8.0, 0.78 / peak) : 1.0;
  if (gain === 1.0) {
    return { cleaned: trimmed, rms, peak, isLikelySilent: false };
  }

  const normalized = new Float32Array(trimmed.length);
  let normSq = 0;
  let normPeak = 0;
  for (let i = 0; i < trimmed.length; i += 1) {
    const v = Math.max(-0.99, Math.min(0.99, trimmed[i] * gain));
    normalized[i] = v;
    normSq += v * v;
    const absV = Math.abs(v);
    if (absV > normPeak) normPeak = absV;
  }
  return {
    cleaned: normalized,
    rms: Math.sqrt(normSq / Math.max(1, normalized.length)),
    peak: normPeak,
    isLikelySilent: false,
  };
}

const WORKLET_PROCESSOR_CODE = `
class PcmFloat32CaptureProcessor extends AudioWorkletProcessor {
  process(inputs) {
    const channelData = inputs[0]?.[0];
    if (channelData && channelData.length > 0) {
      this.port.postMessage(new Float32Array(channelData));
    }
    return true;
  }
}
registerProcessor('bhaavbol-pcm-capture', PcmFloat32CaptureProcessor);
`;

export interface ActiveRecorder {
  stop: () => Promise<RecordedAudioResult>;
  cancel: () => Promise<void>;
}

export async function startLiveMicRecorder(options?: StartRecorderOptions): Promise<ActiveRecorder> {
  const cap = canRecordLiveAudio();
  if (!cap.supported) {
    throw new Error(cap.reason || 'Live microphone capture unavailable');
  }

  const stream = await navigator.mediaDevices.getUserMedia({
    audio: {
      channelCount: 1,
      echoCancellation: true,
      noiseSuppression: true,
      autoGainControl: true,
      sampleRate: { ideal: 16000 },
    },
  });

  const audioCtx = new AudioContext();
  await audioCtx.resume();
  const hardwareRate = audioCtx.sampleRate;

  const blob = new Blob([WORKLET_PROCESSOR_CODE], { type: 'application/javascript' });
  const moduleUrl = URL.createObjectURL(blob);
  const chunks: Float32Array[] = [];
  let lastLevelEmitMs = 0;

  try {
    await audioCtx.audioWorklet.addModule(moduleUrl);
  } finally {
    URL.revokeObjectURL(moduleUrl);
  }

  const source = audioCtx.createMediaStreamSource(stream);
  const workletNode = new AudioWorkletNode(audioCtx, 'bhaavbol-pcm-capture');
  workletNode.port.onmessage = (evt: MessageEvent<Float32Array>) => {
    if (!evt.data) return;
    chunks.push(evt.data);
    if (options?.onLevel) {
      const now = performance.now();
      if (now - lastLevelEmitMs >= 70) {
        lastLevelEmitMs = now;
        let sq = 0;
        for (let i = 0; i < evt.data.length; i += 1) {
          sq += evt.data[i] * evt.data[i];
        }
        const rms = Math.sqrt(sq / Math.max(1, evt.data.length));
        options.onLevel(Math.min(1, rms * 6.5));
      }
    }
  };

  source.connect(workletNode);
  // Keep processing graph alive silently without loudspeaker echo
  const zeroGain = audioCtx.createGain();
  zeroGain.gain.value = 0;
  workletNode.connect(zeroGain);
  zeroGain.connect(audioCtx.destination);

  const teardown = async () => {
    workletNode.disconnect();
    source.disconnect();
    zeroGain.disconnect();
    stream.getTracks().forEach((t) => t.stop());
    if (audioCtx.state !== 'closed') {
      await audioCtx.close();
    }
  };

  return {
    stop: async () => {
      await teardown();
      const totalLen = chunks.reduce((acc, c) => acc + c.length, 0);
      const merged = new Float32Array(totalLen);
      let pos = 0;
      for (const c of chunks) {
        merged.set(c, pos);
        pos += c.length;
      }
      const durationMs = Math.round((totalLen / Math.max(1, hardwareRate)) * 1000);
      const { cleaned, rms, peak, isLikelySilent } = prepareFloat32ForSpeech(merged, hardwareRate);
      const pcm16 = downsampleFloat32ToInt16PCM(cleaned, hardwareRate, 16000);
      return {
        wavBlob: encodeWavPcm16(pcm16, 16000),
        durationMs,
        rms,
        peak,
        isLikelySilent,
      };
    },
    cancel: async () => {
      await teardown();
    },
  };
}
