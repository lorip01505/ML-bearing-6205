"""Digitalizzazione delle dimensioni dello sfaldamento misurate nelle prove UNSW (D77).

Fonte: H. Zhang, P. Borghesani, R. B. Randall, Z. Peng, MSSP 166 (2022) 108466, Fig. 13
(colonna di sinistra, "Spall duration estimation by load signal"), asterischi rossi "measured size".
La pagina 12 dell'articolo si converte prima in immagine a 300 dpi con
    pdftoppm -r 300 -f 12 -l 12 -png "Articolo Zhang 108466.pdf" hi
(l'articolo non si ridistribuisce: si tiene solo il risultato numerico).

Metodo: per ogni pannello (Test 1, 2, 3) si trovano la cornice degli assi e le tacche (pixel grigi
scuri), si associano le tacche ai valori stampati sugli assi e si convertono in mm e giri i centri
degli asterischi rossi. Errore di lettura: circa mezzo pixel, cioe' 0,01-0,02 mm e qualche migliaio di
giri: molto meno della precisione del dato (stampo e microscopio).

Uso: py digitalizza_unsw.py <immagine hi-12.png> <file csv di uscita>
"""
import sys
import numpy as np
from PIL import Image

PANNELLI = {  # test: (riga iniziale, riga finale) della pagina a 300 dpi, valori delle tacche
    1: ((200, 720), [0, 0.1, 0.2, 0.3, 0.4], [0, 2, 4, 6, 8]),
    2: ((720, 1220), [0, 0.5, 1, 1.5, 2], [0, 2, 4, 6]),
    3: ((1220, 1730), [0, 0.2, 0.4, 0.6], [0, 2, 4, 6, 8, 10]),
}
X0, X1 = 560, 1215


def gruppi(idx, gap=3):
    """raggruppa indici consecutivi (distanza <= gap) e restituisce i centri"""
    if len(idx) == 0:
        return []
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= gap:
            cur.append(i)
        else:
            out.append(np.mean(cur)); cur = [i]
    out.append(np.mean(cur))
    return out


def progressione(zero, cand, n, verso):
    """tra i candidati tiene le tacche equidistanti a partire dalla cornice (valore 0): per ogni
    passo possibile conta quanti candidati cadono entro 1,5 px da zero + k*passo; tiene il migliore"""
    cand = [c for c in cand if abs(c - zero) > 6]
    best = []
    for c in cand:
        d = abs(c - zero)
        ok = []
        for k in range(1, n + 1):
            vicini = [x for x in cand if abs(x - (zero + verso * k * d)) < 3]
            if vicini:
                ok.append(vicini[0])
                # passo aggiornato con le tacche gia' trovate (lo spessore della cornice sposta lo zero)
                if len(ok) >= 2:
                    d = abs(ok[-1] - ok[0]) / (len(ok) - 1)
            else:
                break
        if len(ok) > len(best):
            best = ok
    return best


def main(img, out):
    im = np.array(Image.open(img).convert('RGB')).astype(int)
    righe = ['test,giri,L_mm']
    for test, ((r0, r1), xt, yt) in PANNELLI.items():
        a = im[r0:r1, X0:X1]
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        grigio = (r < 200) & (abs(r - g) < 25) & (abs(g - b) < 25)
        h, w = grigio.shape
        col = grigio.sum(0); row = grigio.sum(1)
        c_fr = [i for i in range(w) if col[i] > 0.6 * h]
        r_fr = [i for i in range(h) if row[i] > 0.6 * w]
        left, right = min(c_fr), max(c_fr)
        top, bottom = min(r_fr), max(r_fr)
        # tacche interne: segmenti grigi corti appoggiati agli assi (si escludono i 3 pixel
        # vicini alla cornice); la cornice in basso/a sinistra vale 0 su entrambi gli assi
        def su_riga(rr):
            return set(i for i in range(left + 4, right - 3) if grigio[rr, i])
        def su_col(cc):
            return set(i for i in range(top + 4, bottom - 3) if grigio[i, cc])
        cx_ = sorted(su_riga(bottom - 2) & su_riga(bottom - 3) & su_riga(bottom - 4))
        cy_ = sorted(su_col(left + 2) & su_col(left + 3) & su_col(left + 4))
        tx = [left] + progressione(left, gruppi(cx_), len(xt) - 1, +1)
        ty = [bottom] + progressione(bottom, gruppi(cy_), len(yt) - 1, -1)
        nx = min(len(tx), len(xt)); ny = min(len(ty), len(yt))
        assert nx >= 3 and ny >= 3, (test, tx, ty)
        px = np.polyfit(tx[:nx], xt[:nx], 1)
        py = np.polyfit(ty[:ny], yt[:ny], 1)
        # controllo: le tacche devono essere equidistanti (residuo < 1 pixel)
        res_x = np.max(np.abs(np.polyval(np.polyfit(xt[:nx], tx[:nx], 1), xt[:nx]) - np.array(tx[:nx])))
        res_y = np.max(np.abs(np.polyval(np.polyfit(yt[:ny], ty[:ny], 1), yt[:ny]) - np.array(ty[:ny])))
        assert res_x < 1.5 and res_y < 1.5, (test, tx, ty, res_x, res_y)
        rosso = (r > 200) & (g < 150) & (b < 120)
        ys, xs = np.nonzero(rosso)
        # asterischi: gruppi di pixel rossi vicini (fuori dalla legenda, in alto a sinistra)
        pts = list(zip(xs, ys))
        cl = []
        for (x, y) in pts:
            for c in cl:
                if abs(c[0] - x) < 9 and abs(c[1] - y) < 9:
                    c[2].append((x, y)); c[0] = np.mean([p[0] for p in c[2]]); c[1] = np.mean([p[1] for p in c[2]])
                    break
            else:
                cl.append([x, y, [(x, y)]])
        for cx, cy, pp in cl:
            if len(pp) < 15:
                continue
            gx = np.polyval(px, cx); gy = np.polyval(py, cy)
            if gx < -0.01 * xt[-1] or not (left <= cx <= right and top <= cy <= bottom):
                continue
            # la legenda sta in alto a sinistra, sopra la curva: si esclude il suo asterisco
            if cy - top < 0.25 * (bottom - top) and cx - left < 0.3 * (right - left):
                continue
            righe.append(f'{test},{round(gx * 1e6)},{gy:.2f}')
        print(f'Test {test}: cornice x {left}-{right}, y {top}-{bottom}; tacche x {np.round(tx[:nx])}, y {np.round(ty[:ny])}; residui {res_x:.2f} {res_y:.2f} px')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(righe) + '\n')
    print('\n'.join(righe))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
