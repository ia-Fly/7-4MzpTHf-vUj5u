"""Fun fact 07 : sans voix (crédits ElevenLabs épuisés jusqu'au 15/12). Musique = formats/funfacts/score.mp3 (drone de la banque, 0 crédit),
pulsation hypnotique toutes les 2 s (= période des anneaux), bruitages synthétisés (0 crédit). Boucle sans couture sur 26 s."""
import numpy as np, librosa, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfiltfilt
SR = 48000; D = 26.0; N = int(D * SR)
REPO = '/home/claude/7-4mzpthf-vuj5u/formats/funfacts/'
m = librosa.load(REPO + 'score.mp3', sr=SR, mono=True)[0]
X = int(2.0 * SR)
mus = m[:N].copy(); fi = np.linspace(0, 1, X)
mus[:X] = m[:X] * fi + m[N:N + X] * (1 - fi)          # la fin se fond dans le début : boucle sans couture
mus = mus / np.sqrt(np.mean(mus ** 2)) * 0.1
out = np.zeros(N)
def put(t, x, g):
    i = int(t * SR) % N
    for k in range(len(x)): break
    e = i + len(x)
    if e <= N: out[i:e] += g * x
    else: out[i:] += g * x[:N - i]; out[:e - N] += g * x[N - i:]   # ce qui dépasse revient au début (boucle)
def pulse(t, g):                                       # battement grave, doux
    n = int(0.5 * SR); tt = np.arange(n) / SR
    put(t, np.sin(2 * np.pi * (52 + 30 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 9) * np.minimum(1, tt / 0.01), g)
def pop(t, g, f0=900):
    n = int(0.09 * SR); tt = np.arange(n) / SR; put(t, np.sin(2 * np.pi * (f0 + 800 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 45), g)
def tick(t, g):
    n = int(0.03 * SR); x = np.random.RandomState(int(t * 100)).randn(n) * np.exp(-np.arange(n) / SR * 250)
    x = np.convolve(x, [1, -0.95], 'same'); put(t, x / np.max(np.abs(x)), g)
def swell(t, d, g, lo, hi, seed=1):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.random.RandomState(seed).randn(n)
    x = sosfiltfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x); x /= np.max(np.abs(x))
    put(t, x * np.sin(np.pi * tt / d) ** 2, g)
def chime(t, g):
    for j, f in enumerate([1320, 1760, 2640]):
        n = int(0.7 * SR); tt = np.arange(n) / SR; put(t + j * 0.07, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6), g)
def thump(t, g, f=80):
    n = int(0.35 * SR); tt = np.arange(n) / SR; put(t, np.sin(2 * np.pi * (f + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12), g)
for k in range(13): pulse(k * 2.0, 0.35)              # 13 battements par boucle
for t in [2.20, 4.40, 7.30, 12.70, 15.00, 19.90, 23.70]: pop(t, 0.05, 700)   # changement de phrase
thump(9.90, 0.25)                                     # carte AAO
swell(10.4, 1.2, 0.04, 400, 2500, 3)                  # barre qui rétrécit
pop(17.10, 0.07, 1100)                                # puce 20-20-20
swell(20.25, 0.6, 0.07, 1500, 6000, 5)                # clignement (frottement de paupière)
chime(20.75, 0.06)                                    # œil réhydraté
pop(21.60, 0.06, 800)                                 # carte abonnement
tick(22.55, 0.12); pop(22.62, 0.09, 1400)             # clic + ABONNÉ
mix = mus + out
meter = pyln.Meter(SR); lu = meter.integrated_loudness(mix)
mix = mix * 10 ** ((-13.2 - lu) / 20)
mix = np.tanh(mix * 1.1) / 1.1
mix = mix / max(1, np.max(np.abs(mix)) / 0.89)
print('LUFS final', round(meter.integrated_loudness(mix), 2))
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print('musique', round(db(mus), 1), 'fx', round(db(out), 1))
sf.write('/home/claude/ff7/out/mix.wav', mix, SR)
