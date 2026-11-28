/**
 * Secure-Context Guarded AudioWorklet Capture + Explicit Float32 -> 16 kHz Int16 PCM Downsampler.
 * Strictly zero browser Speech API dependency and zero uncaught errors on HTTP remote origins.
 */

export interface MicCapabilityCheck {
  supported: boolean;
  reason?: string;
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
  stop: () => Promise<Blob>;
  cancel: () => Promise<void>;
}

export async function startLiveMicRecorder(): Promise<ActiveRecorder> {
  const cap = canRecordLiveAudio();
  if (!cap.supported) {
    throw new Error(cap.reason || 'Live microphone capture unavailable');
  }

  const stream = await navigator.mediaDevices.getUserMedia({
    audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true },
  });

  const audioCtx = new AudioContext();
  await audioCtx.resume();
  const hardwareRate = audioCtx.sampleRate;

  const blob = new Blob([WORKLET_PROCESSOR_CODE], { type: 'application/javascript' });
  const moduleUrl = URL.createObjectURL(blob);
  const chunks: Float32Array[] = [];

  try {
    await audioCtx.audioWorklet.addModule(moduleUrl);
  } finally {
    URL.revokeObjectURL(moduleUrl);
  }

  const source = audioCtx.createMediaStreamSource(stream);
  const workletNode = new AudioWorkletNode(audioCtx, 'bhaavbol-pcm-capture');
  workletNode.port.onmessage = (evt: MessageEvent<Float32Array>) => {
    if (evt.data) chunks.push(evt.data);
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
      const pcm16 = downsampleFloat32ToInt16PCM(merged, hardwareRate, 16000);
      return encodeWavPcm16(pcm16, 16000);
    },
    cancel: async () => {
      await teardown();
    },
  };
}
