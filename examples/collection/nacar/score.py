"""Compose a 12-second stereo music cue from oscillators and filtered noise."""
import math
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
LENGTH = 12


def build(dest: Path):
    mix = np.zeros((SR * LENGTH, 2))
    rng = np.random.default_rng(803)

    def add(start, data, pan=0., send=.24):
        # Stereo early reflections followed by progressively more diffuse taps.
        for delay, gain, balance in [(0., 1., pan), (.111, send, -.68),
                                     (.191, send*.68, .72), (.375, send*.50, -pan),
                                     (.594, send*.27, .52), (.750, send*.22, -.57)]:
            low = round((start + delay)*SR)
            high = min(len(mix), low + len(data))
            if high <= low:
                return
            gains = np.sqrt([.5-.5*balance, .5+.5*balance])
            mix[low:high] += gain*data[:high-low, None]*gains

    def bell(start, midi, strength, pan, sustain=1.7, attack=.022):
        t = np.arange(int(4.*SR))/SR
        angle = math.tau*440*2**((midi-69)/12)*t
        wavelet = np.sin(angle + .25*np.sin(2*angle)*np.exp(-8*t))
        wavelet += .24*np.sin(angle*1.003)+.19*np.sin(2.005*angle)*np.exp(-3*t)
        wavelet += .084*np.sin(3.012*angle)*np.exp(-6*t)
        wavelet += .041*np.sin(5.024*angle)*np.exp(-8*t)
        add(start, strength*wavelet*np.exp(-t/sustain)*(1-np.exp(-t/attack)), pan)

    chords = [(38, 57, 61, 64, 66), (33, 56, 61, 64, 71),
              (35, 54, 57, 62, 66), (38, 57, 61, 64, 66)]
    for bar, chord in enumerate(chords):
        beat = 3*bar
        bell(beat, chord[0], .65, 0, 1.65, .051)
        for i, pitch in enumerate(chord[1:]):
            bell(beat+i*.048, pitch, .21, (-1)**i*.42, 1.26, .032)
    notes = [(0,81),(.75,78),(1.125,76),(2.25,73),(3,76),(3.75,73),
             (4.5,71),(5.625,73),(6,78),(6.75,81),(7.5,85),(8.625,81),
             (9,78),(9.75,76),(10.125,73),(10.5,74)]
    for i, (onset, pitch) in enumerate(notes):
        bell(onset, pitch, .30 if onset % 3 == 0 else .21,
             .15*math.cos(i), .76, .009)
    for onset in [.02, 3, 6, 9]:
        t = np.arange(SR)/SR
        add(onset, np.sin(math.tau*(55*t+1.25*(1-np.exp(-35*t))))*
            (1-np.exp(-t*136))*np.exp(-t*7)*.58, .0, .08)
    # Water resonances align with the separation and exit of the suspended drop.
    for start, hz in [(5.235, 485), (5.47, 807), (5.69, 1182)]:
        t = np.arange(SR)/SR
        add(start, .38*np.sin(math.tau*hz*(t+.73*t*t))*np.exp(-t*16)*
            (1.-np.exp(-t*310)), rng.uniform(-.4,.4), .38)
    for start in [1.98, 4.98, 7.98]:
        t = np.arange(int(SR*1.40))/SR
        noise = np.convolve(rng.normal(size=t.shape), np.hanning(19)/9, 'same')
        add(start, .106*noise*np.exp(-((t-.94)/.22)**2), -.24)
    t = np.arange(len(mix))/SR
    mix *= np.clip((LENGTH-.018-t)/1.18,0.,1.)[:, None]
    mix *= np.clip(t/.007, 0.,1.)[:, None]
    # Integrated level and true peak are bounded for the final stereo cue.
    with wave.open(str(dest/'score.wav'), 'wb') as wav:
        wav.setparams((2, 2, SR, 0, 'NONE', 'not compressed'))
        wav.writeframes((mix / np.max(np.abs(mix))*29000).astype('<i2').tobytes())
    subprocess.run([
        'ffmpeg', '-loglevel', 'error', '-y', '-i', str(dest/'score.wav'),
        '-af', 'loudnorm=I=-16:LRA=7:TP=-1.8', '-ar', str(SR), '-ac', '2',
        str(dest/'mix.wav')], check=True)
    (dest/'score.wav').unlink()


if __name__ == '__main__':
    import sys
    build(Path(sys.argv[1]))
