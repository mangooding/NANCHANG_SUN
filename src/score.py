"""江风捎来一封信 · NANCHANG SUN

36 bars in 4/4. The pitch numbers are MIDI note numbers. Cue coordinates
are (bar, beat) counting from zero. No soundfonts, loops or recordings.
Run with Python + NumPy + SciPy to make audio/score.wav.
"""
from pathlib import Path
import os
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".lib"))
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy import signal, ndimage

SR, SECONDS, BPM = 48000, 72, 120
BEAT, N = 60/BPM, SR*SECONDS
R = np.random.default_rng(8668)
r = R.uniform
TAU, F = 2*np.pi, np.float32
sin, exp = np.sin, np.exp
mix = np.zeros((2, N), F)
room = np.zeros_like(mix)
air = np.zeros_like(mix)


def hz(n):
    return 440*2**((n-69)/12)


def line(s):
    return np.arange(round(s*SR), dtype=F)/SR


def fade(t, attack=.003, tail=.04):
    return np.minimum(1, t/attack)*np.minimum(1, (t[-1]-t)/tail)


def band(x, lo, hi, n=2):
    sos = signal.butter(n, (lo, hi), btype='bandpass', fs=SR, output='sos')
    return signal.sosfilt(sos, x).astype(F)


def noise(t, lo, hi, n=2):
    a = band(R.standard_normal(len(t), dtype=F), lo, hi, n)
    return a / max(a.std(), 1.e-7)


def pan_in(when, x, level, pan=0, wet=.2, long=0):
    first = round(when*SR)
    left = max(-first, 0)
    right = min(N-first, len(x))
    if right <= left:
        return
    dest = slice(first+left, first+right)
    x = x[left:right]*level
    for i, u in enumerate((-1, 1)):
        a = x * np.sqrt((1+pan*u)*.5)
        mix[i, dest] += a
        if wet:
            room[i, dest] += wet*a
        if long:
            air[i, dest] += long*a


def at(bar, b=0, feel=.007):
    # Slightly lengthen the first eighth of each beat.
    return (bar*4+b)*BEAT + .013*np.sin(np.pi*b)**2 + r(-feel, feel)


def string(when, n, dur, vol, kind="silk", pan=-.23):
    """Hammered and picked strings. Partial decay varies with pitch,
    picking position, bridge impedance, and the two courses' detuning."""
    piano = kind == "piano"
    guitar = kind == "wood"
    f = hz(n+r(-.04, .04))
    t = line(dur+(.31 if piano else .16))
    w = TAU*f*t
    bend = f*.00023*(1-exp(-43*t))
    if guitar:
        pos, stiff, damp, rise = r(.19, .33), .000035, 3.1, .0018
    elif piano:
        pos, stiff, damp, rise = .13, .00023, 1.35, .004
    else:
        pos, stiff, damp, rise = r(.112, .165), .000075, 1.77, .0014
        # A little pressure on the left-hand side of the bridge.
        bend += .12*np.clip((t-.16)*3, 0, 1)*sin(TAU*r(4, 5)*t)
    y = np.zeros_like(t)
    for h in range(1, min(15, int(11100/f)+1)):
        amp = np.sin(np.pi*pos*h)/(np.sin(np.pi*pos)*h**1.57)
        if piano:
            amp *= (.77 if h == 2 else 1)*np.exp(-h*.124)
        if guitar:
            amp *= 1.22 if 145 < f*h < 330 else .92
        phase = h*(w*np.sqrt(1+stiff*h*h) + bend)
        decay = damp*(f/420)**.24*(.66+.28*h+.017*h*h)
        tone = sin(phase)
        if piano or (not guitar and h < 6):
            tone = .65*tone+.35*sin(phase*(1+.00133/h**.3))
        y += amp*exp(-t*decay)*tone
    y += (.031 if piano else .047)*noise(t, 760, 7400)*exp(-108*t)
    y += .063*sin(TAU*r(175, 215)*t)*exp(-42*t)
    y *= fade(t, rise, t[-1]-dur)
    pan_in(when, y, vol*r(.89, 1.08), pan, .20, .13 if guitar else .33)


def reeds(when, n, dur, vol, pan=.07, scoop=.48):
    """Air-jet excitation, delayed vibrato and a short octave chiff."""
    f = hz(n+r(-.035, .035))
    t = line(dur+.105)
    jet = .65+.27*sin(np.pi*t/t[-1])+.04*noise(t, 6, 18)
    vib = sin(TAU*r(4.69, 5.4)*t+r(-.3, .3))*np.clip((t-.09)*3, 0, 1)
    pitch = .115*vib-scoop*exp(-t/.034)-.16*exp((t-t[-1])/.056)
    ph = TAU*f/SR*np.cumsum(2**(pitch/12), dtype=np.float64)
    edge = .043*noise(t, f*.75, f*1.34)+.022*noise(t, f*1.55, 6400)
    h2 = .21+.34*exp(-t/.035)
    y = (sin(ph)+jet*h2*sin(2*ph+.72)+jet*.129*sin(3*ph)
         +.056*sin(4*ph-.27)+.032*sin(5*ph)+edge)*jet
    y *= fade(t, min(dur*.29, .056), .13)
    pan_in(when-.015, y.astype(F), vol*(590/f)**.33, pan, .21, .43)


def mallet(when, n, dur, vol, pan=.20):
    f = hz(n)
    t = line(dur+.20)
    w = TAU*f*t
    a = sin(w)*exp(-t*6.5)+.29*sin(4.015*w)*exp(-t*25)
    a += .087*sin(9.04*w+.37)*exp(-t*53)
    a += .095*noise(t, 460, 3500)*exp(-t*66)
    pan_in(when, a*fade(t, .0013, .13), vol, pan, .26, .22)


def bass(when, n, dur, vol):
    f = hz(n)
    t = line(dur+.087)
    w = TAU*f*t+.33*(1-exp(-40*t))
    y = (sin(w)+.53*sin(2*w+.21)*exp(-3*t)+.16*sin(3*w)*exp(-4*t)
         +.09*sin(4*w)*exp(-13*t)+.05*sin(6*w)*exp(-28*t))
    y = np.tanh(y*1.38)*exp(-1.54*t)*fade(t, .008, .105)
    pan_in(when, y, vol, 0, .048)


def swell(bar, notes, vol, beats=4):
    """Soft ensemble for the lift above the river."""
    t = line(beats*BEAT+.63)
    amp = np.sin(np.pi*.5*fade(t, .47, .76))*(.79-.21*np.cos(TAU*t/t[-1]))
    for n in notes:
        f = hz(n)
        for side in (-1, 1):
            part = np.zeros_like(t)
            for _ in range(3):
                drift = 1+r(-.0047, .0047)+.003*sin(TAU*r(4.3, 5.9)*t+r(0, 6))
                phase = TAU*f/SR*np.cumsum(drift, dtype=np.float64)+r(0, 6)
                for i in range(1, 8):
                    part += sin(i*phase)/i**1.29
            part = band(part, 147, 3100)
            pan_in(at(bar, -.12, .02), part*amp, vol*.42, side*.62, .14, .46)


def kit(when, instrument, vol, pan=0):
    if instrument == 'kick':
        t = line(.39)
        w = TAU*(52*t+1.83*(1-exp(-42*t)))
        y = np.tanh(1.62*sin(w)+.45*sin(w*2)*exp(-t*39))*exp(-t*10)
        y += .13*noise(t, 400, 2700)*exp(-201*t)
        wet = .048
    elif instrument == 'rim':
        t = line(.172)
        y = (sin(TAU*436*t)+.48*sin(TAU*1141*t)+.38*sin(TAU*1805*t))*exp(-61*t)
        y += .81*noise(t, 780, 4600)*exp(-t*68)
        wet = .34
    elif instrument == 'clap':
        t = line(.31)
        y = np.zeros_like(t)
        for d in [0, .009, .017, .031]:
            y += np.where(t < d, 0, exp(-np.maximum(0, t-d)*(19 if d>.03 else 143)))
        y *= .53*noise(t, 965, 6770)
        y += .30*sin(TAU*202*t)*exp(-t*19)
        wet = .38
    elif instrument == 'wash':
        t = line(1.9)
        y = (noise(t, 4180, 14300)+.42*noise(t, 907, 9600))*exp(-t*2.83)
        wet = .26
    else:
        t = line(.139)
        y = noise(t, r(5100, 5700), r(11000, 14900))*exp(-t*r(30, 49))
        y *= fade(t, r(.008, .024))
        wet = .22
    pan_in(when, y*fade(t, .0009, .023), vol, pan, wet)


# D major. Bass, open guitar voicing, upper string section.
HARMONY = {
    'D':  (38, (50, 57, 62, 66, 76), (57, 64, 66)),
    'F':  (42, (54, 57, 62, 64, 69), (57, 62, 66)),
    'G':  (43, (50, 55, 59, 66, 69), (55, 62, 71)),
    'A':  (33, (52, 57, 61, 66, 71), (57, 61, 64)),
    'As': (33, (52, 55, 59, 62, 69), (55, 62, 64)),
    'C':  (37, (52, 57, 61, 64, 71), (57, 64, 69)),
    'B':  (35, (54, 57, 62, 66, 73), (54, 62, 69)),
    'm':  (42, (54, 57, 61, 64, 69), (57, 61, 64)),
    'e':  (40, (52, 55, 59, 62, 66), (55, 59, 66)),
    'E':  (44, (52, 56, 59, 64, 71), (56, 59, 64)),
    'T':  (38, (50, 57, 60, 66, 69), (57, 60, 66)),
}

CHART = [
    'D', 'G', 'F', 'e As', 'B', 'As A',
    'D', 'F', 'G', 'E', 'G', 'As A',
    'G', 'F', 'e', 'As A', 'D', 'T',
    'G', 'A', 'm', 'B', 'e', 'As A',
    'D', 'C', 'G', 'As A', 'B', 'G A',
    'D', 'F', 'G', 'As A', 'D', 'D'
]


def chord(bar, beat):
    halves = CHART[bar].split()
    return HARMONY[halves[-1 if beat >= 2 else 0]]


def strum(bar, b, notes, strength, length, rev=False):
    onset = at(bar, b)-.008
    for i, n in enumerate(notes[::-1] if rev else notes):
        string(onset+i*.008, n, length, strength*(1-.042*i), 'wood', -.37)


def backing():
    for bar in range(36):
        _, voicing, pad = chord(bar, 0)
        # Dynamic map in six-bar groups, with deliberate gaps for cutaways.
        energy = [.72, 1.01, .72, 1.07, 1.17, .74][bar//6]
        for b in (0, 2):
            root, notes, _ = chord(bar, b)
            if bar > 34 or (b and bar in (0, 1, 12, 30, 34)):
                continue
            bass(at(bar, b)+.007, root, .87 if b == 0 else .61,
                 (.234 if b == 0 else .177)*energy)
            if bar in (6, 7, 8, 9, 10, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28):
                bass(at(bar, b+1.5), root+(12 if b == 0 else 7), .14, .128*energy)
            if not b or len(CHART[bar])>1:
                for i, n in enumerate(notes[:4]):
                    string(at(bar, b)+.012*i, n, 1.54 if bar!=34 else 3.1,
                           .064*energy, 'piano', .31)
        if bar >= 34:
            continue
        if bar in (0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 30, 31, 32, 33):
            pattern = (0, 2, 3, 1, 2, 4, 3, 2) if bar%2 else (1, 2, 3, 4, 3, 2, 1, 3)
            for i, key in enumerate(pattern):
                if (bar in (0, 12, 30) and i in (0, 3, 6)) or (i>5 and bar in (5, 17, 33)):
                    continue
                n = chord(bar, i/2)[1][key]
                string(at(bar, i/2), n, .69, .089 if i%4==0 else .067, 'wood', -.41)
        else:
            for b, level, length in [(0, .078, .31), (.75, .046, .09), (1.5, .081, .38),
                                     (2.5, .061, .14), (3, .071, .12), (3.5, .049, .21)]:
                if (bar in (11, 23, 29) and b>1.5) or (bar in (9, 20, 26) and b==.75):
                    continue
                strum(bar, b, chord(bar, b)[1][1:], level*energy, length, b%1 != 0)
        if bar in (2, 4, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 28, 30, 31, 32):
            swell(bar, pad, .042 if 20<=bar<30 else .029)
        if bar in (15, 23, 27, 29, 33):
            swell(bar, (57, 64, 71), .042)
    swell(34, (57, 62, 66, 76), .036, 5)


def rhythm():
    for bar in range(2, 34):
        if bar in (12, 13, 30, 32, 33):
            continue
        build = 18 <= bar < 30
        light = bar < 6 or 14 <= bar < 18 or bar == 31
        v = .60 if light else 1.07 if build else .93
        # Brushes, hand percussion, syncopated low drum.
        for i in range(8):
            if (light and i%2==0) or (bar in (5, 11, 23, 29) and i>4):
                continue
            kit(at(bar, i*.5)-.014, 'brush', v*r(.028, .037)*(.63 if i%2==0 else 1),
                .36 if i%2==1 else -.17)
        hits = [0, 2] if light else [0, 1.5, 2.75] if bar%2 else [0, 1.5, 2, 3.5]
        for b in hits:
            if b>1.5 and bar in (5, 11, 23, 29):
                continue
            kit(at(bar, b, .002), 'kick', (.26 if b%1==0 else .168)*v)
        for b in (1, 3):
            if b==3 and bar in (5, 11, 17, 23, 29):
                continue
            kit(at(bar, b)+.004, 'rim', .103*v, -.13)
            if build or (bar in range(6, 12) and b==3):
                kit(at(bar, b)+.008, 'clap', .117*v, .12)
            if bar%3==0 and b==1:
                kit(at(bar, b+.75), 'rim', .038*v, .37)
        if bar in (5, 11, 17, 23, 29):
            for i, b in enumerate((2, 2.5, 2.75, 3.5)):
                kit(at(bar, b), 'rim', (.086, .066, .046, .074)[i]*v, -.4+i*.24)
    for bar in (2, 6, 12, 18, 24, 30):
        kit(at(bar), 'wash', .044 if bar in (6, 24) else .027, .21)


# Phrase notation is (offset in beats, pitch, held beats).
LETTER = [
    [(.50,66,.45), (1,69,.49), (1.5,71,.85), (2.5,76,.47), (3,74,1.27)],
    [(.50,71,.50), (1,69,1.12), (2.5,66,.41), (3,67,.64)],
    [(0,66,.82), (1,69,.46), (1.5,74,.8), (2.5,76,.45), (3,78,1.11)],
    [(.25,79,.62), (1,76,.68), (2,74,.38), (2.5,71,.44), (3,69,.67)],
    [(0,74,.8), (1,78,.46), (1.5,81,1.16), (3,78,.46), (3.5,76,.47)],
    [(0,74,1.35), (1.5,76,.38), (2,73,.69), (2.75,71,.25), (3,69,.64)]
]
MARKET = [
    [(0,74,.65), (1.5,69,.29), (2,71,.25), (2.75,74,.2), (3,78,.6)],
    [(.5,76,.29), (1,74,.39), (2,69,.44), (2.5,66,.36), (3.5,69,.3)],
    [(0,71,.68), (1.5,67,.33), (2,69,.23), (2.75,71,.18), (3,74,.65)],
    [(.5,76,.37), (1,71,.34), (1.5,68,.36), (2.5,71,.7), (3.5,76,.27)],
    [(0,74,.46), (.5,71,.34), (1.5,69,.54), (2.5,67,.44), (3,66,.69)],
    [(0,64,.6), (1,67,.44), (1.5,69,.33), (2,73,.86)]
]
LOTUS = [
    [(.5,86,.21), (.75,83,1.86), (3,81,.82)],
    [(0,78,1.23), (1.5,76,.45), (2,74,1.38)],
    [(.5,71,.42), (1,74,.39), (1.5,76,1.15), (3,78,.64)],
    [(0,76,1.39), (1.5,74,.3), (2,73,1.33)],
    [(0,69,.47), (.5,71,.67), (1.5,76,.48), (2,74,1.44)],
    [(.25,72,.84), (1.5,69,.78), (2.5,66,.64)]
]
RIDE = [
    [(0,67,.85), (1,69,.4), (1.5,71,.7), (2.5,74,.47), (3,71,.33), (3.5,69,.3)],
    [(0,64,.71), (1,69,.39), (1.5,71,.65), (2.5,73,.39), (3,76,.79)],
    [(0,69,.91), (1,71,.41), (1.5,73,.72), (2.5,76,.45), (3,73,.36), (3.5,69,.33)],
    [(0,66,.65), (1,71,.47), (1.5,74,.7), (2.5,76,.37), (3,78,.84)],
    [(0,79,.88), (1.5,78,.8), (2.5,76,.4), (3,74,.54)],
    [(0,71,.42), (.5,74,.43), (1,76,.36), (1.5,81,1.33)]
]
KITE = [
    [(0,78,.87), (1,81,.44), (1.5,83,.87), (2.5,88,.4), (3,86,1.04)],
    [(.25,85,.43), (.75,83,.54), (1.5,81,.86), (2.5,76,.37), (3,81,.73)],
    [(0,79,.83), (1,78,.39), (1.5,79,.86), (2.5,81,.42), (3,83,.96)],
    [(0,81,.72), (1,76,.47), (1.5,74,.5), (2,73,.87), (3,69,.57)],
    [(0,74,.84), (1,78,.42), (1.5,81,.78), (2.5,83,1.27)],
    [(0,79,.74), (1,78,.43), (1.5,76,.39), (2,73,1.20)]
]
SHORE = [
    [(0,74,1.91), (2.5,69,.33), (3,71,.91)],
    [(0,76,.61), (1,74,1.47), (3,69,.64)],
    [(.50,66,.45), (1,69,.47), (1.5,71,.82), (2.5,76,.44), (3,74,1.24)],
    [(.5,71,.38), (1,69,.73), (2,73,1.34)],
    [(0,74,2.8)], []
]


def tune():
    for bar, notes in enumerate(LETTER+MARKET+LOTUS+RIDE+KITE+SHORE):
        for b, n, length in notes:
            onset = at(bar, b)
            d = length*BEAT
            a = (.89 if length<.5 else 1.0)*r(.92, 1.04)
            if bar<6:
                string(onset, n, d+.21, .225*a, "silk", -.09)
                string(onset+.013, n-12, d+.12, .112*a, "piano", .12)
                if bar in (2, 3, 4, 5):
                    reeds(onset, n, d*.95, .106*a, .14)
            elif bar<12:
                mallet(onset, n, d+.08, .275*a)
                string(onset-.008, n-12 if b%1==.5 else n, d+.05, .165*a, "wood", -.13)
                if length>.58:
                    string(onset+.016, n+12, d+.05, .058*a, "piano", .33)
            elif bar<18:
                reeds(onset, n, d, .20*a, .015, .82 if d>.5 else .26)
                if length>.65:
                    string(onset+.021, n-12, d+.13, .116*a, "silk", -.20)
            elif bar<24:
                string(onset, n, d+.08, .232*a, "piano", .14)
                string(onset+.013, n-12, d+.13, .148*a, "silk", -.15)
                if bar>=20:
                    mallet(onset, n, d, .137*a, .13)
                if bar>=22:
                    reeds(onset, n, d, .115*a)
            elif bar<30:
                reeds(onset, n, d, .21*a, -.04)
                string(onset-.014, n-12, d+.09, .185*a, "silk", -.18)
                string(onset+.005, n-12, d+.14, .162*a, "piano", .24)
            else:
                string(onset, n, d+.48, .189*a, "piano", -.13)
                string(onset+.018, n, d+.38, .142*a, "silk", .11)
                if bar in (30, 31, 34):
                    reeds(onset, n, d, .105*a)
    # A single rippling answer, from the left to the right of the image.
    for bar, offset, run in [
            (0, 0, [62, 69, 74]), (5, 3, [69, 71, 74, 76]),
            (11, 3, [64, 69, 73, 76]), (13, 3, [62, 66, 69]),
            (15, 3, [61, 64, 69]), (17, 3, [60, 62, 66, 69]),
            (23, 3, [69, 73, 76, 81]), (29, 3, [81, 76, 73, 69]),
            (34, .42, [57, 62, 66, 69, 74, 81, 86])]:
        step = .36 if bar==34 else .25 if bar else .17
        for i, n in enumerate(run):
            string(at(bar, offset+i*step), n, 1.93 if bar==34 else .44,
                   .109 if bar==34 else .082, 'silk', -.44+.87*i/len(run))


def scenery():
    # Lapping water below the opening and final scenes.
    for start, seconds in [(0, 10), (26.8, 9), (59.6, 12.4)]:
        t = line(seconds)
        env = fade(t, .25, 1.25)
        for side in (-1, 1):
            wavelet = .5+.22*sin(TAU*.32*t+side)+.15*sin(TAU*.59*t)
            hiss = .65*noise(t, 235, 1620)+.42*noise(t, 1900, 10300)
            pan_in(start, env*wavelet*hiss, .014, .88*side, .048)
        for _ in range(round(seconds*26)):
            d = r(0, seconds-.1)
            tt = line(.082)
            f = r(350, 2570)
            pop = sin(TAU*f*tt*(1+r(1.3, 4.6)*tt))*exp(-tt*r(66, 150))
            pan_in(start+d, pop*fade(tt, .002, .02), r(.004, .025)*env[int(d*SR)],
                   r(-.84, .84), .35)
    # Chirps in two alternating registers.
    for start, p, base in [(.11, -.58, 2120), (1.74, .64, 2680),
                           (24.23, -.57, 2340), (27.48, .69, 1940),
                           (61.24, .56, 2520), (69.67, -.54, 1980)]:
        for off, mult, end, dur in [(0, 1., 1.23, .18), (.24, 1.27, .95, .149),
                                    (.47, 1., 1.42, .22)]:
            t = line(dur)
            u = t/dur
            freq = base*(mult*(1-u)+end*u+.14*sin(TAU*.67*u)+.027*sin(TAU*32*t))
            w = TAU/SR*np.cumsum(freq, dtype=np.float64)
            bird = (sin(w)+.081*sin(2*w))*np.sin(np.pi*u)**1.4
            pan_in(start+off, bird, r(.018, .034), p, .38, .42)
    # Two porcelain taps and a little steam.
    for onset, f in [(15.76, 1051), (16.03, 1299), (17.76, 1025)]:
        t = line(.40)
        w = TAU*f*t
        tap = (sin(w)+.52*sin(1.72*w)+.31*sin(3.68*w))*exp(-t*18)
        pan_in(onset, tap*fade(t, .001, .1), .061, .32, .24)
    t = line(2.25)
    pan_in(17.42, noise(t, 1930, 9600)*fade(t, .40, 1.71), .012, -.43, .15)
    # Two mechanical bicycle bell strikes; near-degenerate modes beat.
    for onset, pan in [(42.27, -.54), (42.48, -.24), (44.57, .47)]:
        t = line(1.13)
        w = TAU*1376*t
        bell = (.59*sin(w)+.41*sin(1.0031*w)+.29*sin(2.42*w)*exp(-t*5)
                +.20*sin(3.88*w)*exp(-t*14))*exp(-t*4.6)
        pan_in(onset, bell*fade(t, .0013, .25), .073, pan, .32, .38)
    for center in (11.99, 35.98, 47.98, 59.98):
        t = line(1.35)
        breeze = noise(t, 380, 5700)*np.exp(-((t-.86)/.31)**2)
        pan_in(center-.86, breeze*fade(t), .025, -.32, .38, .26)


def acoustics():
    # Independent early reflections and diffuse, darkening stereo tails.
    for bus, rt, pre in [(room, .74, .011), (air, 2.16, .033)]:
        t = line(rt)
        for side in (0, 1):
            x = .84*bus[side]+.39*bus[1-side]
            env = exp(-t*6.9/rt)*fade(t, .027, .045)
            ir = (.64*noise(t, 214, 6200)+.45*noise(t, 214, 2340))*env
            ir *= .74/np.sqrt(np.dot(ir, ir))
            for d, g in [(.003, .51), (.017, -.33), (.036, .29), (.057, -.23)]:
                ir[int(SR*(d+r(0, .007)))] += g
            pos = round(SR*pre)
            mix[side, pos:] += signal.oaconvolve(x, ir)[:N-pos]
            if bus is air:
                delay = round(SR*(.375 if side else .5))
                mix[side, delay:] += .148*band(x, 456, 5700)[:N-delay]


def master():
    env = fade(line(SECONDS), .07, 1.42)
    for i in (0, 1):
        mix[i] = band(mix[i], 32, 16900)*env
    # Linked stereo level riding and a short look-ahead peak limiter.
    ms = mix.reshape(2, -1, 48)
    energy = (ms**2).mean(axis=(0, 2))
    local = np.sqrt(np.maximum(ndimage.uniform_filter1d(energy, 346), 1.e-8))
    gain = np.minimum(1., (.119/local)**.48)
    ms *= ndimage.gaussian_filter1d(gain, 82)[None, :, None]
    mix[:] *= .15/np.sqrt((mix**2).mean())
    peak = np.maximum(np.abs(ms).max(axis=(0, 2)), 1.e-8)
    gain = np.minimum(1., .825/peak)
    gain = ndimage.minimum_filter1d(gain, 29, origin=4)
    gain = ndimage.gaussian_filter1d(gain, 3.8)
    mix[:] *= np.interp(np.arange(N)/48, np.arange(len(gain)), gain)
    mix[:] *= min(1., .845/np.abs(mix).max())
    path = ROOT/'audio'/'score.wav'
    path.parent.mkdir(exist_ok=True)
    assert np.isfinite(mix).all()
    with wave.open(str(path), 'wb') as out:
        out.setparams((2, 3, SR, N, 'NONE', 'uncompressed'))
        for s in range(0, N, SR):
            data = mix[:, s:s+SR].T.copy()
            pcm = np.rint(data*8388607+R.triangular(-1., 0., 1., data.shape))
            out.writeframes(pcm.astype('<i4').view('u1').reshape(-1, 4)[:, :3].tobytes())
    print('RMS dB per 6 s', np.round(10*np.log10((mix**2).reshape(2, -1, SR*6).mean(axis=(0, 2))), 1))
    print('Peak dBFS', round(20*np.log10(np.abs(mix).max()), 2), path)


if __name__ == '__main__':
    for stage in (backing, rhythm, tune, scenery, acoustics, master):
        print(stage.__name__, flush=True)
        stage()
