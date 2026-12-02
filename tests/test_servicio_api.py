import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from seguridad import api
from seguridad import config
from seguridad import servicio as S
from tests._datos import panel_sintetico

RAIZ = Path(__file__).resolve().parents[1]


class TestPronostico(unittest.TestCase):
    def test_estructura_y_orden_de_cuantiles(self):
        Y, C = panel_sintetico()
        out = S.calcular_pronostico(Y, C)
        self.assertEqual(len(out["pronostico"]), 6 * Y.shape[1])
        for f in out["pronostico"]:
            self.assertLessEqual(f["q10"], f["mediana"] + 1e-9)
            self.assertLessEqual(f["mediana"], f["q90"] + 1e-9)
        base = Y.iloc[-3:].mean()
        h1 = {f["localidad"]: f["mediana"] for f in out["pronostico"] if f["h"] == 1}
        for loc in Y.columns:
            self.assertAlmostEqual(h1[loc], base[loc], places=6)

    def test_ventana_de_calibracion_es_causal_y_excluye_imputados(self):
        """Prueba sintetica (corre tambien en CI): no depende del dato real."""
        from seguridad import conformal as CF
        filas = [{"s": s_, "h": h, "objetivo": 0.1 * s_, "es_anomalo": s_ == 30} for s_ in range(60) for h in (1, 3)]
        P = pd.DataFrame(filas)
        P.loc[(P.s == 40) & (P.h == 3), "objetivo"] = np.nan
        cal = CF.ventana_calibracion(P, i=50, h=3, primer_origen=10, ventana=24)
        self.assertEqual(set(cal.h), {3})
        self.assertEqual(int(cal.s.max()), 47)                     # j <= i - h
        self.assertEqual(int(cal.s.min()), 24)                     # 24 posiciones: 24..47
        self.assertNotIn(30, set(cal.s))                           # objetivo imputado fuera
        self.assertNotIn(40, set(cal.s))                           # objetivo desconocido fuera
        cal2 = CF.ventana_calibracion(P, i=50, h=3, primer_origen=30, ventana=24)
        self.assertEqual(int(cal2.s.min()), 31)                    # respeta primer_origen (y el imputado 30)

    def test_el_pronostico_usa_la_misma_calibracion_que_la_ventana(self):
        Y, C = panel_sintetico()
        out = S.calcular_pronostico(Y, C)
        n = {f["h"]: f["origenes_calibracion"] for f in out["pronostico"]}
        for h in range(1, 7):
            self.assertLessEqual(n[h], 24)
            self.assertGreaterEqual(n[h], 12)

    @unittest.skipUnless((RAIZ / "reports" / "fase2_predicciones.csv").exists() and config.ARCHIVO_NORMALIZADO.exists(),
                         "requiere los datos y los reportes del proyecto")
    def test_reproduce_mm3_conformal_de_la_fase_2(self):
        from seguridad import features as F
        from seguridad.panel import cargar_normalizado, imputar_anomalia, panel_mensual
        df = cargar_normalizado()
        Y = imputar_anomalia(panel_mensual(S.DELITO))
        C = F.series_ciudad(df, Y.index)
        s = 98                                                     # origen 2026-03
        out = S.calcular_pronostico(Y.iloc[:s], C.iloc[:s])
        f2 = pd.read_csv(RAIZ / "reports" / "fase2_predicciones.csv", parse_dates=["origen"])
        f2 = f2[(f2.modelo == "mm3_conformal") & (f2.origen == Y.index[s])]
        mio = pd.DataFrame(out["pronostico"]).rename(columns={"q10": "q10_m", "q90": "q90_m"})
        j = f2.merge(mio, on=["h", "localidad"])
        self.assertEqual(len(j), 6 * Y.shape[1])
        np.testing.assert_allclose(j.q10.to_numpy(), j.q10_m.to_numpy(), rtol=1e-6, atol=1e-6)
        np.testing.assert_allclose(j.q90.to_numpy(), j.q90_m.to_numpy(), rtol=1e-6, atol=1e-6)


class TestApi(unittest.TestCase):
    def setUp(self):
        Y, C = panel_sintetico()
        datos = S.calcular_pronostico(Y, C)
        datos["advertencias"] = S.ADVERTENCIAS
        self.prov = {"pronostico": lambda: datos, "monitor": lambda: {"ok": True}}

    def test_salud(self):
        self.assertEqual(api.responder("/salud", self.prov), (200, {"estado": "ok"}))

    def test_filtros(self):
        st, b = api.responder("/pronostico?h=2&localidad=LOC1", self.prov)
        self.assertEqual(st, 200)
        self.assertEqual({f["h"] for f in b["pronostico"]}, {2})
        self.assertEqual({f["localidad"] for f in b["pronostico"]}, {"loc1"})
        self.assertTrue(b["advertencias"])                         # siempre se entregan las advertencias

    def test_acentos_y_formas_unicode(self):
        import unicodedata
        datos = {"pronostico": [{"h": 1, "localidad": "Ciudad Bolívar", "mediana": 1.0, "q10": 0.5, "q90": 2.0}], "advertencias": ["x"]}
        prov = {"pronostico": lambda: datos, "monitor": lambda: {}}
        for q in ("Ciudad%20Bolivar", "ciudad%20bol%C3%ADvar", "Ciudad%20Bol%C3%ADvar".replace("%C3%AD", "i%CC%81")):
            self.assertEqual(api.responder("/pronostico?localidad=" + q, prov)[0], 200, q)

    def test_h_estricto(self):
        self.assertEqual(api.responder("/pronostico?h=%D9%A3", self.prov)[0], 400)      # digito arabe
        self.assertEqual(api.responder("/pronostico?h=1&h=99", self.prov)[0], 400)
        self.assertEqual(api.responder("/pronostico?h=6", self.prov)[0], 200)

    def test_errores(self):
        self.assertEqual(api.responder("/pronostico?h=9", self.prov)[0], 400)
        self.assertEqual(api.responder("/pronostico?h=abc", self.prov)[0], 400)
        self.assertEqual(api.responder("/pronostico?localidad=xx", self.prov)[0], 404)
        self.assertEqual(api.responder("/otra", self.prov)[0], 404)


if __name__ == "__main__":
    unittest.main()
