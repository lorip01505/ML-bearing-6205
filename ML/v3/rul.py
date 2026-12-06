"""RUL con un modello di degrado bayesiano, lineare o esponenziale (D75, D76, D88, D89).

Modelli (Predictive Maintenance Toolbox: linearDegradationModel ed exponentialDegradationModel; il
secondo e' quello di Gebraeel, "Sensory-Updated Residual Life Distributions for Components with
Exponential Degradation Patterns", IEEE Trans. Automation Science and Engineering 3(4), 2006, 382-393):
    lineare:      S(tau) = a + b*tau + eps
    esponenziale: S(tau) = theta*exp(b*tau + eps - sigma^2/2)  ->  ln S = a + b*tau + eps
Tutti e due sono regressioni lineari in (a, b) (su S o su ln S): con una prior gaussiana su (a, b) e
sigma^2 noto la posterior e' gaussiana in forma chiusa. Fine vita: S = 6 mm (D66).

TEMPO (D88):
  - tau = giri da INIZIO CRESCITA (prima misura dell'indicatore >= 1,5 mm, D68): il RUL si conta dalla
    comparsa dello sfaldamento (tesi di H. Zhang, §2.1.2), e cosi' la prior di una vita puo' venire
    dalle altre anche se la fase "ferma" dura tempi molto diversi;
  - in GIRI EQUIVALENTI: giri*(P/P_rif)^3, P_rif = 10,5 kN, perche' la vita a fatica di un cuscinetto a
    sfere scala come (C/P)^3 (ISO 281): rende confrontabili prove a 10,5 e 7 kN.
"""
import numpy as np

SOGLIA = 6.0
P_RIF = 10.5   # kN


def giri_equivalenti(giri, carico_kN):
    return np.asarray(giri, float) * (carico_kN / P_RIF) ** 3


def _y(S, tipo):
    S = np.asarray(S, float)
    return np.log(S) if tipo == 'esponenziale' else S


class Degrado:
    def __init__(self, tipo, mu0, cov0, sigma2):
        self.tipo = tipo
        self.mu0 = np.asarray(mu0, float); self.cov0 = np.asarray(cov0, float)
        self.sigma2 = float(sigma2)
        self.mu, self.cov = self.mu0.copy(), self.cov0.copy()

    def aggiorna(self, tau, S):
        tau = np.asarray(tau, float); y = _y(S, self.tipo)
        X = np.column_stack([np.ones_like(tau), tau])
        P0 = np.linalg.inv(self.cov0)
        Pn = P0 + X.T @ X / self.sigma2
        self.cov = np.linalg.inv(Pn)
        self.mu = self.cov @ (P0 @ self.mu0 + X.T @ y / self.sigma2)
        return self

    def rul(self, tau_ora, n=20000, seme=0, soglia=SOGLIA):
        """mediana e intervallo 5-95 % del RUL [stessa unita' di tau]. soglia: fine vita (6 mm di
        default, D66; per l'indicatore di salute di D95 la soglia viene dalle vite di allenamento)"""
        rng = np.random.default_rng(seme)
        ab = rng.multivariate_normal(self.mu, self.cov, n)
        soglia = _y(soglia, self.tipo)
        b = ab[:, 1]
        t = np.full(n, np.inf)
        ok = b > 0                                   # b <= 0: il difetto non cresce, fine vita mai
        t[ok] = (soglia - ab[ok, 0]) / b[ok]
        r = np.maximum(t - tau_ora, 0)
        # quota dei campioni in cui il difetto non arriva mai a 6 mm: se supera il 5 % il limite
        # superiore dell'intervallo 5-95 % non esiste (intervallo "illimitato", D91)
        self.frazione_infinita = float(np.mean(~np.isfinite(r)))
        r = np.where(np.isfinite(r), r, 1e9)
        return float(np.median(r)), float(np.percentile(r, 5)), float(np.percentile(r, 95))


def stima_parametri(tau, S, tipo):
    """minimi quadrati di una vita: (a, b) e varianza del residuo"""
    tau = np.asarray(tau, float); y = _y(S, tipo)
    X = np.column_stack([np.ones_like(tau), tau])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ coef
    s2 = float(res.var(ddof=2)) if len(tau) > 2 else float('nan')
    r2 = 1 - res.var() / y.var()
    return coef, s2, float(r2)


def prior_da_altre(coef_altre, s2_altre, gonfia=2.0):
    """prior dalle altre vite (D76): media dei parametri; deviazione standard = gonfia * massimo scarto
    dalla media, piu' un minimo del 25 %: con due sole vite la varianza stimata non e' affidabile"""
    C = np.array(coef_altre)
    mu0 = C.mean(0)
    sp = np.abs(C - mu0).max(0)
    var = (gonfia * sp) ** 2 + (0.25 * np.abs(mu0)) ** 2
    s2 = np.nanmean(s2_altre)
    return mu0, np.diag(var), float(s2)


def alfa_lambda(rul_pred, rul_vero, alfa=0.2):
    """True se la previsione cade entro +-alfa del RUL vero (Saxena et al., PHM 2008)"""
    return abs(rul_pred - rul_vero) <= alfa * rul_vero
