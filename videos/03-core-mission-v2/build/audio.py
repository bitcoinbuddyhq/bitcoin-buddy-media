"""Original stereo score and foley. All timings in seconds on the film timeline."""
from pathlib import Path
import wave
import numpy as np

SR = 44100
DURATION = 55
OUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio' / 'score.wav'
rng = np.random.default_rng(208)
mix = np.zeros((2, SR * DURATION))
tau = 2 * np.pi


def clock(length):
    return np.arange(round(length*SR)) / SR


def play(start, tone, gain, pan=0):
    i = round(start*SR)
    n = min(len(tone), mix.shape[1]-i)
    if n > 0:
        mix[:, i:i+n] += np.sqrt([[1-pan], [1+pan]]) * gain * tone[:n]


def envelope(t, attack, release):
    return np.clip(t/attack, 0, 1) * np.clip((t[-1]-t)/release, 0, 1)


def noise(t, width):
    # Smoothed noise for the different materials, from room air to paper.
    raw = rng.standard_normal(len(t)+width)
    total = np.cumsum(raw)
    return (total[width:] - total[:-width])/np.sqrt(width)


def hz(midi):
    return 440*2**((midi-69)/12)


def piano(at, note, volume, length=3.6, pan=0, bright=1):
    """Felt hammer, three detuned strings and progressively sharper upper partials."""
    t = clock(length)
    f = hz(note)
    ph = f * tau * t
    y = np.zeros_like(t)
    for k, amplitude in enumerate([1, .51, .24, .19, .055, .04, .022], 1):
        p = ph * k * np.sqrt(1+.00013*k*k)
        partial = (.50*np.sin(p) + .29*np.sin(p*1.00135) + .21*np.sin(p*.9988))
        decay = (.75+.40*k**1.24)*(f/220)**.33
        y += amplitude * (1 if k == 1 else bright) * np.exp(-decay*t) * partial
    y += .095 * np.exp(-60*t) * noise(t,13)
    y *= envelope(t,.006,.25)
    play(at, y, volume, pan)
    play(at+.028, y, volume*.14, -.65)
    play(at+.048, y, volume*.11, .8)
    play(at+.362, y, volume*.083, -pan)


def pad(at, notes, length, volume):
    t = clock(length)
    for i, note in enumerate(notes):
        ph = tau * hz(note) * t
        vib = .12*np.sin(2*tau*t + i)
        y = .58*np.sin(ph + vib) + .24*np.sin(1.003*ph) + .16*np.sin(2*ph+vib)
        y *= np.sin(envelope(t,.55,.89)*np.pi/2)**2
        play(at, y, volume, (-1)**i*.44)


def pulse(at, gain, low=49):
    t = clock(.63)
    phase = tau * (low*t + 3.62*(1-np.exp(-30*t)))
    y = (np.sin(phase) + .3*np.sin(2*phase)*np.exp(-7*t))*np.exp(-9*t)
    play(at, y*envelope(t,.003,.08), gain)


def brush(at, gain, pan):
    t = clock(.119)
    x = noise(t, 2)
    y = (x - np.roll(x, 2)) * np.exp(-32*t)
    play(at, y*envelope(t,.011,.024), gain, pan)


def opening():
    # A small motif in C minor. The last repeated note gives way to the fall.
    pad(.0, [48, 55, 62, 63], 4.92, .060)
    pad(3.52, [41, 48, 56, 62], 3.59, .075)
    for beat in range(8):
        at = .04+.836*beat
        pulse(at,.21,65.4)
        pulse(at+.212,.09,59)
        if beat > 2:
            brush(at+.43,.015,.47)
    for at, note, level in [(.05,36,.24),(.65,67,.112),(1.51,72,.122),(2.29,74,.108),
                             (3.32,55,.098),(3.84,41,.16),(4.59,65,.103),(5.44,62,.11)]:
        piano(at, note, level, bright=.62)
    t = clock(.85)
    slide = np.sin(tau*(267*t-117*t*t)) + .58*np.sin(tau*(133*t-58*t*t))
    play(6.1, slide * np.sin(np.pi*t/t[-1])**2, .11)
    pulse(6.79,.38,40)
    mix[:,round(6.91*SR):round(7.08*SR)] *= np.linspace(1,0,round(7.08*SR)-round(6.91*SR))
    mix[:,round(7.08*SR):] = 0

    # One notification. No musical bed until after the question.
    t = clock(1.28)
    for offset, f, amp in [(0,830.61,.18),(.124,1108.73,.20)]:
        x = sum(np.sin(tau*f*k*t)*g*np.exp(-t*decay)
                for k,g,decay in [(1,1,5.4),(1.004,.25,6),(2.011,.14,12),(3.65,.07,21)])
        play(9.74+offset,x*envelope(t,.004,.09),amp)
    piano(13.35,48,.14,bright=.55)
    piano(13.81,55,.075,bright=.72)
    pad(13.26,[43,53,62],2.91,.044)
    # Tape spool in reverse on the transition into the earlier conversation.
    t = clock(.69)
    chirp = np.sin(tau*(104*t + 466*t*t))
    play(15.64,(chirp*.5+noise(t,35)*.3)*np.sin(t*np.pi/t[-1])**2,.087)
    piano(16.16,60,.118)
    piano(16.32,55,.114)
    piano(16.47,48,.12)
    pad(17.45,[48,55,63,70],3.76,.045)
    piano(18.05,60,.11)
    piano(19.21,63,.08)
    piano(20.34,55,.10)


def books():
    for i in range(7):
        at = 20.79 + i*.285
        t = clock(.24)
        air = noise(t, 18)*np.sin(t*np.pi/t[-1])**2
        play(at-.23, air, .024, .37)
        impact = np.sin(tau*(172-11*i)*t)*np.exp(-25*t) + .75*noise(t,90)*np.exp(-26*t)
        pages = (noise(t,4)*.44+noise(t,17)*.53)*np.exp(-49*t)
        y = (impact+pages)*envelope(t,.002,.052)
        play(at,y,.103+.008*i,.22)
        play(at+.058,y,.025,-.08)
        if i == 6:
            pulse(at,.32,54)
    piano(24.01,43,.105,bright=.58)
    piano(24.94,36,.201)
    piano(24.95,48,.101)
    t = clock(.35)
    play(25.12,noise(t,8)*np.sin(np.pi*t/.35)**2,.023,.17)


def daylight():
    # Eight bars, then a held tonic. C minor opens into E-flat major.
    beat = .70
    bars = [
        (32, [51,55,60,67]), (39, [55,58,62,65]), (34, [53,58,60,65]),
        (36, [51,55,58,62]), (32, [51,55,60,67]), (39, [55,58,62,65]),
        (29, [53,56,60,63]), (34, [53,58,60,65]), (39, [55,58,62,67])]
    for i,(root,chord) in enumerate(bars):
        now = 27.22+i*4*beat
        final = i==8
        pad(now-.38,chord,5.59 if final else 3.89,.044 if final else .030)
        piano(now,root,.189,4.14,bright=1.25)
        for j,note in enumerate(chord):
            piano(now+.017*j,note,.084 if final else .070,pan=(j-1.5)*.22)
        if final:
            continue
        if i in (1,3,4,6,7):
            piano(now+2.5*beat,root+12,.088,1.55,pan=.16)
        if i in (1,2,3,4,5,6,7):
            pulse(now,.175)
            pulse(now+2.52*beat,.109)
            for j in (1,3):
                brush(now+j*beat,.027,.26)
                t = clock(.21)
                tap = np.sin(tau*396*t) + .5*np.sin(tau*575*t) + noise(t,11)*.54
                play(now+j*beat,tap*np.exp(-43*t)*envelope(t,.004,.05),.052,-.18)
            for j in (0.5,1.55,2.5,3.55):
                brush(now+j*beat,.011,-.29)

    # Leave room for the friend's replies in the middle of the conversation.
    melody = [(0,67),(.76,72),(1.5,74),(2.5,75),(4.5,70),(5.52,67),(6.5,65),
              (8,65),(8.75,70),(10,72),(11.55,70),(12,67),(14.5,63),
              (16,67),(17.5,72),(19,70),(20.5,65),(22.1,67),
              (23.5,68),(24,72),(25.51,75),(26.5,77),(28,74),(29.5,70),
              (30.50,65),(32,67),(33,70),(33.75,74),(34.5,75)]
    for i,(pos,note) in enumerate(melody):
        piano(27.22+pos*beat,note,.091 if i%3 else .116,pan=.18,bright=.85)


if __name__ == '__main__':
    opening()
    books()
    daylight()
    mix[:,-SR*2:] *= np.linspace(1,0,SR*2)**2
    # Gentle saturation preserves the dynamics between dialogue, foley and score.
    samples = np.tanh(mix*1.15)
    samples *= .85/np.max(np.abs(samples))
    OUT.parent.mkdir(exist_ok=True, parents=True)
    with wave.open(str(OUT), 'wb') as output:
        output.setparams((2,2,SR,0,'NONE','PCM'))
        output.writeframes(np.round(samples.T*32767).astype('<i2').tobytes())
    print('Built assets/audio/score.wav')
