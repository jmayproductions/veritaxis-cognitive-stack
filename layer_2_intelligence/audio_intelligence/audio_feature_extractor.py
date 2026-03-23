# audio_feature_extractor.py
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import librosa
import numpy as np
import contextlib
import os
import multiprocessing
import signal

@contextlib.contextmanager
def suppress_stderr():
    with open(os.devnull, 'w') as devnull:
        old_stderr = os.dup(2)
        os.dup2(devnull.fileno(), 2)
        try:
            yield
        finally:
            os.dup2(old_stderr, 2)

def _safe_extract(path, queue):
    try:
        with suppress_stderr():
            y, sr = librosa.load(path, sr=None)

        duration = librosa.get_duration(y=y, sr=sr)
        rms = librosa.feature.rms(y=y)[0]
        silence_ratio = np.mean(rms < 0.01)
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        key_idx = np.argmax(np.mean(chroma, axis=1))
        key = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"][key_idx]
        S = np.abs(librosa.stft(y))
        freqs = librosa.fft_frequencies(sr=sr)
        low_end_energy = np.mean(S[freqs < 150]) / np.mean(S + 1e-6)
        y_harm, y_perc = librosa.effects.hpss(y)
        has_vocals = np.mean(np.abs(y_harm)) > np.mean(np.abs(y_perc)) * 1.2

        queue.put({
            "bpm": tempo,
            "key": key,
            "low_end_energy": low_end_energy,
            "has_vocals": has_vocals,
            "duration": duration,
            "silence_ratio": silence_ratio,
            "is_loop": duration <= 20 and silence_ratio < 0.2,
            "label": "untagged"
        })
    except Exception as e:
        queue.put(f"[ERROR] {e}")

def extract_features(file_path, timeout=10):
    ctx = multiprocessing.get_context("spawn")
    queue = ctx.Queue()
    p = ctx.Process(target=_safe_extract, args=(file_path, queue))
    p.start()
    p.join(timeout)

    if p.is_alive():
        p.terminate()
        raise TimeoutError(f"Feature extraction timed out for {file_path}")

    result = queue.get()
    if isinstance(result, dict):
        return result
    else:
        raise RuntimeError(f"Extraction failed for {file_path}: {result}")
