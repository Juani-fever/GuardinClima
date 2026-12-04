"""Pruebas unitarias y de integración para GuardianClima ITBA."""

import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests
from openpyxl import load_workbook

import main as app_main
from scripts import generar_documento_pdf as pdf_script
from scripts.generar_excel_graficos import generar_excel_desde_csv
from src import ai_advisor, analytics, config, security, storage, ui, weather_api


class TestSecurity(unittest.TestCase):
    def test_validar_nombre_usuario(self):
        self.assertTrue(security.validar_nombre_usuario("juana_itba1")[0])
        self.assertFalse(security.validar_nombre_usuario("ab")[0])
        self.assertFalse(security.validar_nombre_usuario("con espacios")[0])
        self.assertFalse(security.validar_nombre_usuario("=CMD()")[0])
        self.assertFalse(security.validar_nombre_usuario("user,csv")[0])

    def test_validar_contrasena(self):
        ok = security.validar_contrasena("ClimaSeguro!2026", username="juan")
        self.assertTrue(ok["valida"])
        self.assertEqual(ok["nivel"], "Muy Fuerte")
        self.assertEqual(ok["reglas_incumplidas"], [])

        debil = security.validar_contrasena("123456", username="juan")
        self.assertFalse(debil["valida"])
        self.assertIn("Tu contraseña no cumple con:", debil["mensaje"])
        self.assertIn("Para hacerla más segura, considerá:", debil["mensaje"])

        con_usr = security.validar_contrasena("JuaniSeguro!99", username="juani")
        self.assertFalse(con_usr["valida"])

        con_espacio = security.validar_contrasena("Clima 2026!", username="ana")
        self.assertFalse(con_espacio["valida"])

    def test_generar_sugerencia_y_credencial(self):
        for _ in range(10):
            sug = security.generar_sugerencia_contrasena(12, username="tester")
            self.assertTrue(security.validar_contrasena(sug, username="tester")["valida"])

        self.assertTrue(security.verificar_credencial("Clave!123", "Clave!123"))
        self.assertFalse(security.verificar_credencial("Clave!123", "clave!123"))

    def test_sanitizar_csv_y_ocultar_key(self):
        self.assertEqual(security.sanitizar_celda_csv("=SUM(A1:A2)"), "'=SUM(A1:A2)")
        self.assertEqual(security.sanitizar_celda_csv("Buenos\nAires"), "Buenos Aires")

        limpio = security.ocultar_api_key("Error en ?appid=MI_KEY_123", "MI_KEY_123")
        self.assertNotIn("MI_KEY_123", limpio)
        self.assertIn("[OCULTA]", limpio)

        h1 = security.ejemplo_hash_con_sal("MismaClave!2026")
        h2 = security.ejemplo_hash_con_sal("MismaClave!2026")
        self.assertNotEqual(h1["salt"], h2["salt"])
        self.assertNotEqual(h1["hash"], h2["hash"])


class TestStorage(unittest.TestCase):
    def test_registro_login_y_bom(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_u = Path(tmpdir) / "usuarios.csv"
            ok, _ = storage.registrar_usuario("Maria_ITBA", "Fuerte!2026", ruta=ruta_u)
            self.assertTrue(ok)
            self.assertTrue(storage.usuario_existe("maria_itba", ruta=ruta_u))

            ok_dup, _ = storage.registrar_usuario("maria_itba", "Otra!2026", ruta=ruta_u)
            self.assertFalse(ok_dup)

            auth_ok, canon = storage.autenticar_usuario("MARIA_ITBA", "Fuerte!2026", ruta=ruta_u)
            self.assertTrue(auth_ok)
            self.assertEqual(canon, "Maria_ITBA")

            ruta_bom = Path(tmpdir) / "usuarios_bom.csv"
            with ruta_bom.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(storage.COLUMNAS_USUARIOS)
                w.writerow(["bom_user", "ClaveBom!2026"])
            self.assertTrue(storage.usuario_existe("bom_user", ruta=ruta_bom))

    def test_historial_negativos_corruptos_y_permission_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_h = Path(tmpdir) / "historial.csv"
            consulta = {
                "NombreDeUsuario": "Maria_ITBA",
                "Ciudad": "Ushuaia",
                "Fecha_Hora": "2026-12-01 08:30:00",
                "Temperatura_C": -4.5,
                "Condicion_Clima": "nevada ligera",
                "Humedad_Porcentaje": 82,
                "Viento_kmh": 28.8,
            }
            self.assertTrue(storage.guardar_consulta_clima(consulta, ruta=ruta_h)[0])
            self.assertIn("-4.5", ruta_h.read_text(encoding="utf-8"))

            with ruta_h.open("a", encoding="utf-8", newline="") as f:
                csv.writer(f).writerow(["pepe", "Salta", "2026-12-01", "ERROR", "soleado", "40", "10"])

            registros = storage.leer_historial(ruta=ruta_h)
            self.assertEqual(len(registros), 1)
            self.assertEqual(registros[0]["Temperatura_C"], -4.5)

            with patch.object(Path, "open", side_effect=PermissionError("en uso")):
                ok, msg = storage.guardar_consulta_clima(consulta, ruta=ruta_h)
            self.assertFalse(ok)
            self.assertIn("Excel", msg)


class TestAPIs(unittest.TestCase):
    def test_weather_api_exito_y_errores(self):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {
            "name": "Buenos Aires",
            "sys": {"country": "AR"},
            "main": {"temp": 24.3, "feels_like": 25.0, "humidity": 60},
            "weather": [{"description": "Cielo Claro"}],
            "wind": {"speed": 5.0},
        }
        with patch("src.weather_api.requests.get", return_value=mock_resp):
            datos, err = weather_api.obtener_clima_actual("Buenos Aires", api_key="DEMO_KEY")
        self.assertIsNone(err)
        self.assertEqual(datos["viento_kmh"], 18.0)

        clave = "SECRETO_OWM_999"
        r404 = MagicMock(status_code=404)
        r404.raise_for_status.side_effect = requests.exceptions.HTTPError("404", response=r404)
        with patch("src.weather_api.requests.get", return_value=r404):
            _, err_404 = weather_api.obtener_clima_actual("NoExiste", api_key=clave)
        self.assertIn("No se encontró", err_404)

        with patch("src.weather_api.requests.get", side_effect=requests.exceptions.Timeout("t")):
            _, err_to = weather_api.obtener_clima_actual("Lima", api_key=clave)
        self.assertIn("tiempo de espera", err_to)

    def test_ai_advisor_exito_fallback_404_y_error_429(self):
        clima = {
            "ciudad": "Buenos Aires",
            "temperatura_c": 16.5,
            "condicion_clima": "lluvia ligera",
            "humedad_porcentaje": 84,
            "viento_kmh": 22.0,
        }
        prompt = ai_advisor.construir_prompt_vestimenta(clima)
        self.assertIn("Buenos Aires", prompt)
        self.assertIn("16.5", prompt)

        mock_cliente = MagicMock()
        mock_cliente.models.generate_content.side_effect = [
            Exception("404 NOT_FOUND: model not found"),
            MagicMock(text="Llevá campera impermeable."),
        ]
        with patch.object(ai_advisor, "genai") as mock_genai:
            mock_genai.Client.return_value = mock_cliente
            texto, err = ai_advisor.obtener_consejo_vestimenta(clima, api_key="KEY", modelo="viejo")
        self.assertIsNone(err)
        self.assertIn("campera impermeable", texto)

        mock_cliente.models.generate_content.side_effect = Exception("429 RESOURCE_EXHAUSTED")
        with patch.object(ai_advisor, "genai") as mock_genai:
            mock_genai.Client.return_value = mock_cliente
            texto, err = ai_advisor.obtener_consejo_vestimenta(clima, api_key="KEY")
        self.assertIsNone(texto)
        self.assertIn("No se pudo generar el consejo con IA en este momento", err)


class TestAnalyticsExcelAndUI(unittest.TestCase):
    def setUp(self):
        self.historial = [
            {
                "NombreDeUsuario": "ana",
                "Ciudad": "Córdoba",
                "Fecha_Hora": "2026-12-01 18:00:00",
                "Temperatura_C": 25.0,
                "Condicion_Clima": "cielo claro",
                "Humedad_Porcentaje": 50.0,
                "Viento_kmh": 14.0,
            },
            {
                "NombreDeUsuario": "ana",
                "Ciudad": "cordoba",
                "Fecha_Hora": "2026-12-01 09:00:00",
                "Temperatura_C": 17.0,
                "Condicion_Clima": "algo de nubes",
                "Humedad_Porcentaje": 65.0,
                "Viento_kmh": 10.0,
            },
            {
                "NombreDeUsuario": "juan",
                "Ciudad": "Buenos Aires",
                "Fecha_Hora": "2026-12-01 12:00:00",
                "Temperatura_C": 22.0,
                "Condicion_Clima": "cielo claro",
                "Humedad_Porcentaje": 55.0,
                "Viento_kmh": 18.0,
            },
        ]

    def test_analytics_filtrado_y_estadisticas(self):
        filtrado = analytics.filtrar_historial_personal(self.historial, "ANA", "Cordoba")
        self.assertEqual(len(filtrado), 2)
        self.assertEqual(filtrado[0]["Fecha_Hora"], "2026-12-01 09:00:00")

        stats = analytics.calcular_estadisticas_globales(self.historial)
        self.assertEqual(stats["total_consultas"], 3)
        self.assertEqual(stats["ciudades_mas_consultadas"], ["Córdoba"])
        self.assertEqual(stats["temperatura_promedio"], 21.3)

    def test_excel_tres_graficos_y_pdf_existe(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_csv = Path(tmpdir) / "h.csv"
            ruta_xlsx = Path(tmpdir) / "g.xlsx"
            for r in self.historial:
                storage.guardar_consulta_clima(r, ruta=ruta_csv)

            ok, msg = generar_excel_desde_csv(ruta_csv=ruta_csv, ruta_salida=ruta_xlsx)
            self.assertTrue(ok, msg)

            wb = load_workbook(ruta_xlsx)
            self.assertEqual(wb.sheetnames, ["Historial_Global", "Tablas_Resumen", "Graficos"])
            self.assertIsInstance(wb["Historial_Global"]["D2"].value, (int, float))
            tipos = [type(c).__name__ for c in wb["Graficos"]._charts]
            self.assertEqual(tipos, ["BarChart", "LineChart", "PieChart"])

        self.assertTrue(config.PDF_DOCUMENTO_PATH.exists())
        self.assertNotIn("`", Path(pdf_script.__file__).read_text(encoding="utf-8"))

        buf = io.StringIO()
        with patch("sys.stdout", new=buf):
            ui.mostrar_acerca_de()
        for integrante in config.INTEGRANTES:
            self.assertIn(integrante, buf.getvalue())


class TestCLIIntegration(unittest.TestCase):
    def test_flujo_completo_sin_caer_por_ia(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_u = Path(tmpdir) / "usuarios.csv"
            ruta_h = Path(tmpdir) / "historial.csv"

            entradas = iter(
                [
                    "2",
                    "cli_user",
                    "debil",
                    "1",
                    "ClimaFuerte!2026",
                    "1",
                    "Mendoza",
                    "",
                    "2",
                    "Mendoza",
                    "",
                    "3",
                    "",
                    "4",
                    "1",
                    "",
                    "6",
                    "3",
                ]
            )
            clima_mock = {
                "ciudad": "Mendoza",
                "pais": "AR",
                "fecha_hora": "2026-12-02 14:00:00",
                "temperatura_c": 27.4,
                "sensacion_termica_c": 27.0,
                "condicion_clima": "cielo claro",
                "humedad_porcentaje": 32.0,
                "viento_kmh": 14.4,
            }

            salida = io.StringIO()
            with (
                patch("builtins.input", side_effect=lambda *_: next(entradas)),
                patch("sys.stdout", new=salida),
                patch("main.obtener_clima_actual", return_value=(clima_mock, None)),
                patch(
                    "main.obtener_consejo_vestimenta",
                    return_value=(None, "No se pudo generar el consejo con IA en este momento."),
                ),
            ):
                app_main.ejecutar_aplicacion(ruta_usuarios=ruta_u, ruta_historial=ruta_h)

            texto = salida.getvalue()
            self.assertIn("Tu contraseña no cumple con:", texto)
            self.assertIn("Mendoza", texto)
            self.assertIn("No se pudo generar el consejo con IA en este momento", texto)
            self.assertTrue(storage.usuario_existe("cli_user", ruta=ruta_u))
            self.assertEqual(len(storage.leer_historial(ruta=ruta_h)), 1)


if __name__ == "__main__":
    unittest.main()
