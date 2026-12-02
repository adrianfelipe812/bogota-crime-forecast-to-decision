import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from seguridad import monitor as MON


def serie(n=60, caida_en=None, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2018-01-01", periods=n, freq="MS")
    v = 10000 * rng.lognormal(0, 0.03, n)
    if caida_en is not None:
        v[caida_en:] *= 0.5
    return pd.Series(v, index=idx)


class TestMonitor(unittest.TestCase):
    def test_serie_estable_no_alarma(self):
        self.assertEqual(int(MON.alarmas(serie()).alarma.sum()), 0)

    def test_caida_de_nivel_alarma_en_el_mes(self):
        al = MON.alarmas(serie(caida_en=45))
        self.assertTrue(bool(al.loc[pd.Timestamp("2018-01-01") + pd.DateOffset(months=45), "alarma"]))

    def test_es_causal(self):
        s = serie(n=60)
        a1 = MON.alarmas(s)
        s2 = s.copy(); s2.iloc[50:] *= 3.0
        a2 = MON.alarmas(s2)
        pd.testing.assert_frame_equal(a1.loc[:s.index[49]], a2.loc[:s.index[49]])

    @staticmethod
    def _serie_desde_z(zs, z_ultimo):
        """Serie cuyo z_t es exactamente el pedido: total_t = media(t-3..t-1) * exp(z_t)."""
        v = [100.0, 100.0, 100.0]
        for z in list(zs) + [z_ultimo]:
            v.append(float(np.mean(v[-3:])) * float(np.exp(z)))
        return pd.Series(v, index=pd.date_range("2018-01-01", periods=len(v), freq="MS"))

    def test_puntaje_con_valores_calculados_a_mano(self):
        zs = [0.05, -0.05] * 9                                     # 18 z previos: mediana 0, MAD 0,05
        escala = 1.4826 * 0.05
        for z_ult, esperado in ((0.5, 0.5 / escala), (-0.4, -0.4 / escala), (3.5 * escala, 3.5), (4.5 * escala, 4.5)):
            al = MON.alarmas(self._serie_desde_z(zs, z_ult))
            self.assertEqual(len(al), 1)
            self.assertAlmostEqual(float(al.puntaje.iloc[0]), esperado, places=6)
            self.assertEqual(bool(al.alarma.iloc[0]), abs(esperado) > 4.0)

    def test_piso_de_la_escala(self):
        al = MON.alarmas(self._serie_desde_z([0.0] * 18, 0.1))      # MAD = 0 -> escala = piso 0,02
        self.assertAlmostEqual(float(al.puntaje.iloc[0]), 0.1 / 0.02, places=6)

    def test_perturbar_solo_el_mes_t_no_cambia_los_anteriores(self):
        s = serie(n=60)
        s2 = s.copy(); s2.iloc[-1] *= 10
        a1, a2 = MON.alarmas(s), MON.alarmas(s2)
        pd.testing.assert_frame_equal(a1.iloc[:-1], a2.iloc[:-1])

    def test_frescura_al_dia_y_atrasado(self):
        ahora = datetime(2026, 12, 1, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.jsonl"
            p.write_text(json.dumps({"fecha_descarga_utc": (ahora - timedelta(days=3)).isoformat(), "sha256": "ab" * 32}) + "\n")
            self.assertEqual(MON.frescura(p, ahora)["estado"], "al_dia")
            p.write_text(json.dumps({"fecha_descarga_utc": (ahora - timedelta(days=90)).isoformat(), "sha256": "ab" * 32}) + "\n")
            self.assertEqual(MON.frescura(p, ahora)["estado"], "atrasado")
        self.assertEqual(MON.frescura(Path("no_existe.jsonl"), ahora)["estado"], "desconocido")


if __name__ == "__main__":
    unittest.main()
