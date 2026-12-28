"""Il ML della v4: dalle due misure del calo alla lunghezza del difetto in mm.

Tre modelli di tipo diverso imparano dalle stesse prove simulate e la stima e' la loro media, cosi'
non serve sceglierne uno guardando il banco vero. Il margine dice quanto fidarsi: e' l'errore che non
viene superato nel 90 % di prove simulate piu' difficili, mai usate per allenare.
"""
import warnings

import numpy as np

MISURE = ["larghezza_20_mm", "profondita_um"]
LIMITI = (0.3, 10.0)      # [mm] fuori da qui il modello non ha mai visto nulla
SOGLIA_ALLARME = 3.5      # [mm] D100: allarme solo sopra
FIDUCIA = 0.9
# Il limite sul calo basso guarda quello che in simulazione da' un calo alto meta' di piu'. Senza margine dipendeva dal
# caso piu' estremo fra le prove di allenamento, e ogni tanto un difetto da 9 mm diventava da 3. Da 1,2 a 3 non cambia nulla
MARGINE_CALO = 1.5


def modelli():
    # Caricate solo qui: i processi che simulano non ne hanno bisogno e restano leggeri
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
    from sklearn.neural_network import MLPRegressor
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    nucleo = ConstantKernel(4.0) * RBF(np.ones(len(MISURE)), (0.05, 50)) + WhiteKernel(0.05)
    return {
        "processo gaussiano": make_pipeline(
            StandardScaler(), GaussianProcessRegressor(nucleo, normalize_y=True, random_state=0)
        ),
        "alberi": HistGradientBoostingRegressor(
            loss="absolute_error", max_iter=200, learning_rate=0.05, min_samples_leaf=20, random_state=0
        ),
        "rete neurale": make_pipeline(
            StandardScaler(), MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1e-2, max_iter=4000, random_state=0)
        ),
    }


class Stimatore:
    """Si allena per una macchina di cui si conoscono carico, giri e rumore di fondo."""

    def allena(self, prove):
        ingressi, lunghezze = self._ingressi(prove), prove["L_mm"].to_numpy()
        ordine = np.argsort(prove["profondita_um"].to_numpy())
        self._cali = prove["profondita_um"].to_numpy()[ordine]
        self._piu_lungo = np.maximum.accumulate(lunghezze[ordine])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self._modelli = [modello.fit(ingressi, lunghezze) for modello in modelli().values()]
        return self

    def tara_margine(self, prove_difficili, fasce=8):
        """Divide le prove per lunghezza stimata e in ogni fascia prende l'errore che ne copre il 90 %."""
        stime = self._media(prove_difficili)
        errori = np.abs(stime - prove_difficili["L_mm"].to_numpy())
        gruppi = np.array_split(np.argsort(stime), fasce)
        self._centri = np.array([stime[gruppo].mean() for gruppo in gruppi])
        self._margini = np.array([np.quantile(errori[gruppo], FIDUCIA) for gruppo in gruppi])
        return self

    def stima(self, misure):
        """Lunghezza [mm] e margine [mm]."""
        lunghezza = self._media(misure)
        return lunghezza, np.interp(lunghezza, self._centri, self._margini)

    @staticmethod
    def _ingressi(tabella):
        return np.log(tabella[MISURE].clip(lower=0.05).to_numpy(float))

    def _media(self, tabella):
        ingressi = self._ingressi(tabella)
        lunghezza = np.mean([np.clip(modello.predict(ingressi), *LIMITI) for modello in self._modelli], axis=0)
        # Un calo basso non puo' venire da un difetto lungo: non si supera il piu' lungo che in simulazione
        # ha dato un calo cosi' basso. Serve quando il difetto e' minuscolo e si legge la larghezza del rumore
        calo = MARGINE_CALO * tabella["profondita_um"]
        return np.minimum(lunghezza, np.interp(calo, self._cali, self._piu_lungo))
