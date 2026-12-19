"""Bande son synthétisée et originale, en boucle parfaite. bande(duree, sons, graine, sortie)
Sons : {type, t, d durée, f hauteur en Hz, g volume 0-1, n répétitions} ; types : moteur ding pas clac souffle eau bip grave."""
import numpy as np, soundfile as sf, pyloudnorm as pyln
SR = 48000
TYPES = {"moteur", "ding", "pas", "clac", "souffle", "eau", "bip", "grave"}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def note(f, d=.9, k=5):
    u = np.arange(int(d * SR)) / SR
    return (np.sin(2*np.pi*f*u) + .35*np.sin(4*np.pi*f*u)*np.exp(-6*u) + .12*np.sin(8*np.pi*f*u)*np.exp(-14*u)) * np.exp(-k*u) * np.minimum(1, u/.004) * np.minimum(1, (d-u)/.02)


def bruit(rng, d, lo, hi):
    n = max(64, int(d * SR)); X = np.fft.rfft(rng.normal(size=n)); f = np.fft.rfftfreq(n, 1/SR)
    X[(f < lo) | (f > hi)] = 0; x = np.fft.irfft(X, n); return x / (np.abs(x).max() + 1e-9)


def carre(f, d=.9, k=5):
    """Note de console 8-bit : même durée que note(), timbre carré."""
    u = np.arange(int(d * SR)) / SR
    return .8 * sum(np.sin(2*np.pi*h*f*u) / h for h in (1, 3, 5, 7) if h * f < 9000) * np.exp(-2*k*u) * np.minimum(1, u/.003) * np.minimum(1, (d-u)/.02)


def bande(duree, sons, graine, sortie, pixel=False):
    chant = carre if pixel else note
    n = int(round(duree * SR)); L = np.zeros(n); rng = np.random.default_rng(graine)
    def put(x, at, g): np.add.at(L, (int(at * SR) + np.arange(len(x))) % n, x * g)      # la fin déborde sur le début : pas de clic
    G = [[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,67]], [[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,65]],
         [[62,65,69,72],[58,62,65,69],[53,57,60,64],[60,64,67,70]], [[65,69,72,76],[62,65,69,72],[58,62,65,69],[60,64,67,70]]]
    ch = G[graine % 4]; pat = [[0,2,1,3,2,1],[0,1,2,3,1,2],[3,2,1,0,1,2]][graine % 3]
    mes = 4 * max(1, round(duree / 6)); pas = duree / (mes * 6)                          # 6 notes par mesure, nombre entier d'accords
    for k in range(mes * 6):
        a = ch[(k // 6) % 4]; put(chant(hz(a[pat[k % 6]] + 12)), k * pas, .16 if k % 6 else .22)
        if k % 6 == 0: put(note(hz(a[0] - 12), 1.4), k * pas, .34)
    for s in sons:
        t, d, f, g = float(s["t"]), min(float(s.get("d", .5)), duree), s.get("f"), min(1., float(s.get("g", .6))); y = s["type"]; u = np.arange(int(max(d, .02) * SR)) / SR
        env = np.minimum(1, np.minimum(u, d - u) / min(.3, d / 3)).clip(0)
        for r in range(min(12, int(s.get("n", 1)))):
            if y == "moteur": p = 2*np.pi*np.cumsum((f or 95) * (.45 + .55*env)) / SR; put((np.sin(p) + .5*np.sin(2*p) + .3*np.sin(3*p) + .15*np.sin(5*p)) * env, t, .17 * g)
            elif y == "ding": put(chant(hz(88), 1.2), t, .37 * g); put(chant(hz(84), 1.2), t + .16, .37 * g)
            elif y == "bip": put(chant(f or 1200, .18, 9), t + r * .25, .4 * g)
            elif y == "grave": put(note(f or 70, .6, 7), t + r * .3, .8 * g)
            elif y == "pas": x = bruit(rng, .05, 60, 1500); v = np.arange(len(x)) / SR; put(x * np.exp(-70 * v), t + r * .16, .2 * g)
            elif y == "clac": x = bruit(rng, .08, 300, 6000); v = np.arange(len(x)) / SR; put(x * np.exp(-60 * v), t + r * .2, .5 * g)
            elif y == "souffle": x = bruit(rng, d, 900, 7000)[:len(u)]; put(x * env[:len(x)], t, .22 * g)
            elif y == "eau": x = bruit(rng, d, 250, 2600)[:len(u)]; put(x * env[:len(x)] * (.7 + .3*np.sin(2*np.pi*7*u[:len(x)])), t, .3 * g)
            if y in ("moteur", "ding", "souffle", "eau"): break
    x = np.column_stack([L, np.roll(L, int(.011 * SR)) * .9])
    for _ in range(4):                                                                # plafond .72 : l'AAC fait remonter les bruits secs (clac)
        x = x * 10 ** ((-14 - pyln.Meter(SR).integrated_loudness(x)) / 20); x = np.tanh(x / .72) * .72
    sf.write(sortie, x, SR)
