import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pretty_midi
import numpy as np
import re
from unidecode import unidecode

def load_midi(file_path):
    midi = pretty_midi.PrettyMIDI(file_path)
    tempo = midi.estimate_tempo()
    notes = []

    for instrument in midi.instruments:
        if not instrument.is_drum:
            for note in instrument.notes:
                notes.append((note.start, note.pitch))

    notes.sort()
    return tempo, notes

def split_to_syllables(text):
    # Basic syllable splitting (not perfect but gets the job done)
    words = text.strip().split()
    syllables = []
    for word in words:
        chunks = re.findall(r'[^aeiouy]*[aeiouy]+(?:[^aeiouy]|$)?', unidecode(word.lower()))
        if not chunks:
            chunks = [word]
        syllables.extend(chunks)
    return syllables

def map_syllables_to_notes(syllables, notes):
    mapped = []
    for i, syllable in enumerate(syllables):
        if i < len(notes):
            timestamp, pitch = notes[i]
            mapped.append({'syllable': syllable, 'time': timestamp, 'pitch': pitch})
        else:
            break
    return mapped

def print_mapping(mapped):
    print("\n🎵 Syllable to Beat Map:")
    for m in mapped:
        print(f"Time: {m['time']:.2f}s | Pitch: {m['pitch']} | Syllable: {m['syllable']}")

# 🔥 Demo runner
if __name__ == "__main__":
    midi_file = "data/midi/demo.mid"  # Place a test MIDI file here
    text = "Riding on the rhythm of the night"

    tempo, notes = load_midi(midi_file)
    syllables = split_to_syllables(text)
    mapped = map_syllables_to_notes(syllables, notes)
    print_mapping(mapped)
