import subprocess
import unittest
import tempfile
import threading
import json
import os

from http.server import HTTPServer, BaseHTTPRequestHandler

from ejecutar_pruebas import (
    RAIZ,
    BUILD,
    SQLITE,
    SQLITE_OBJ,
    compilar_sqlite,
    leerMovimientos,
    leerLimites,
    ingreso,
    gasto,
    limite
)

PROGRAMA_DIVISAS = BUILD / "finanzas_divisas.exe"
PROGRAMA_PRUEBA = BUILD / "prueba_divisas.exe"

def compilar_version(ejecutable, url=None):

    comando = [
        "gcc",
        "-std=c11",
        "-Wall",
        "-Wextra",
        "-DCON_LIBCURL",
        "-I",
        str(SQLITE)
    ]

    if url is not None:
        comando.append(f'-DURL_DIVISAS="{url}"')

    comando.extend([
        str(RAIZ / "src" / "main.c"),
        str(RAIZ / "src" / "movimientos.c"),
        str(RAIZ / "src" / "validaciones.c"),
        str(RAIZ / "src" / "database.c"),
        str(RAIZ / "src" / "resumen.c"),
        str(RAIZ / "src" / "dias.c"),
        str(RAIZ / "src" / "limites.c"),
        str(RAIZ / "src" / "divisas.c"),
        str(SQLITE_OBJ),
        "-lcurl",
        "-o",
        str(ejecutable)
    ])

    subprocess.run(
        comando,
        cwd=RAIZ,
        check=True,
        timeout=60
    )

# Generar una respuesta ficticia de la API
def respuestaValida():

    return {
        "result": "success",
        "base_code": "USD",
        "rates": {
            "USD": 1,
            "DOP": 60.25
        },
        "time_last_update_utc":
            "Mon, 07 Dec 2026 00:00:00 +0000",
        "time_next_update_unix": 4102444800
    }

# Servidor HTTP para las pruebas
class ServidorDivisas(BaseHTTPRequestHandler):

    def do_GET(self):

        self.server.solicitudes += 1

        respuesta = self.server.respuesta

        self.send_response(self.server.codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(respuesta)))
        self.end_headers()

        try:
            self.wfile.write(respuesta)
        except OSError:
            pass

    def log_message(self, formato, *argumentos):
        pass

def ejecutar(entradas, directorio=None):

    if directorio is None:

        with tempfile.TemporaryDirectory() as temporal:
            return ejecutar(entradas, temporal)

    entorno = os.environ.copy()

    entorno["NO_PROXY"] = "127.0.0.1"
    entorno["no_proxy"] = "127.0.0.1"

    resultado = subprocess.run(
        [str(PROGRAMA_PRUEBA)],
        input=entradas,
        capture_output=True,
        text=True,
        cwd=directorio,
        env=entorno,
        timeout=20,
        check=True
    )

    return resultado.stdout

class PruebasDivisas(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        BUILD.mkdir(exist_ok=True)

        compilar_sqlite()

        # Compilar la version real del programa
        compilar_version(PROGRAMA_DIVISAS)

        # Inicializar el servidor local
        cls.servidor = HTTPServer(
            ("127.0.0.1", 0),
            ServidorDivisas
        )

        cls.hilo = threading.Thread(
            target=cls.servidor.serve_forever,
            daemon=True
        )

        cls.hilo.start()

        cls.addClassCleanup(cls.cerrar_servidor)

        puerto = cls.servidor.server_port

        url = f"http://127.0.0.1:{puerto}/"

        # Compilar la version que utiliza el servidor local
        compilar_version(PROGRAMA_PRUEBA, url)

    @classmethod
    def cerrar_servidor(cls):

        cls.servidor.shutdown()
        cls.hilo.join(timeout=5)
        cls.servidor.server_close()

    def setUp(self):

        self.servidor.codigo = 200
        self.servidor.solicitudes = 0

        self.servidor.respuesta = json.dumps(
            respuestaValida()
        ).encode("utf-8")

    # ==========================================
    # PRUEBAS DE DIVISAS
    # ==========================================

    def test_menu_divisas(self):

        salida = ejecutar("0\n")

        self.assertIn(
            "D. Consultar tasa de cambio USD/DOP",
            salida
        )

        self.assertEqual(
            self.servidor.solicitudes, 0
        )

    def test_tasa_valida(self):

        salida = ejecutar("d\n0\n")

        mensajes = [
            "CONSULTA DE DIVISAS",
            "1 USD = RD$ 60.2500",
            "Actualizacion UTC:",
            "Tasa referencial, no incluye comisiones.",
            "https://www.exchangerate-api.com",
            "Gracias por utilizar el sistema."
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

        self.assertEqual(
            self.servidor.solicitudes, 1
        )

    def test_reutilizacion_tasa(self):

        salida = ejecutar("D\nD\n0\n")

        self.assertEqual(
            self.servidor.solicitudes, 1
        )

        self.assertEqual(
            salida.count("1 USD = RD$ 60.2500"),
            2
        )

        self.assertIn(
            "Tasa recuperada de la memoria de la sesion.",
            salida
        )

    def test_json_invalido(self):

        respuestas = [
            b"{",
            b"Respuesta incorrecta",
            json.dumps(respuestaValida()).encode("utf-8")
            + b"\x00"
        ]

        for respuesta in respuestas:

            with self.subTest(respuesta=respuesta):

                self.servidor.respuesta = respuesta

                salida = ejecutar("D\n0\n")

                self.assertIn(
                    "Respuesta de divisas invalida.",
                    salida
                )

                self.assertNotIn("1 USD = RD$", salida)

    def test_respuesta_invalida(self):

        casos = [
            {"result": "error"},
            {"base_code": "EUR"},
            {"rates": {}},
            {"rates": {"DOP": 0}},
            {"rates": {"DOP": -50}},
            {"rates": {"DOP": "60.25"}},
            {"time_last_update_utc": "Fecha\ninvalida"}
        ]

        for cambios in casos:

            with self.subTest(cambios=cambios):

                datos = respuestaValida()
                datos.update(cambios)

                self.servidor.respuesta = json.dumps(
                    datos
                ).encode("utf-8")

                salida = ejecutar("D\n0\n")

                self.assertIn(
                    "Respuesta de divisas invalida.",
                    salida
                )

                self.assertNotIn("1 USD = RD$", salida)

    def test_error_http(self):

        for codigo in [404, 429, 500]:

            with self.subTest(codigo=codigo):

                self.servidor.codigo = codigo

                salida = ejecutar("D\n0\n")

                self.assertIn(
                    "No se pudo consultar la tasa de cambio.",
                    salida
                )

                self.assertIn(
                    "Gracias por utilizar el sistema.",
                    salida
                )

    def test_respuesta_extensa(self):

        self.servidor.respuesta = b"x" * 40000

        salida = ejecutar("D\n0\n")

        self.assertIn(
            "No se pudo consultar la tasa de cambio.",
            salida
        )

        self.assertNotIn("1 USD = RD$", salida)

    def test_datos_financieros_intactos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("01/12/2026", "Salario", "25000")
                + gasto(
                    "05/12/2026",
                    "Compra",
                    "Alimentacion",
                    "1500"
                )
                + limite(12, 2026, "10000")
                + "0\n",
                temporal
            )

            movimientosAntes = leerMovimientos(temporal)
            limitesAntes = leerLimites(temporal)

            self.assertEqual(len(movimientosAntes), 2)
            self.assertEqual(len(limitesAntes), 1)

            salida = ejecutar("D\n0\n", temporal)

            self.assertIn(
                "1 USD = RD$ 60.2500",
                salida
            )

            self.assertEqual(
                leerMovimientos(temporal),
                movimientosAntes
            )

            self.assertEqual(
                leerLimites(temporal),
                limitesAntes
            )

if __name__ == "__main__":

    print("==========================================", flush=True)
    print("       PRUEBAS DE DIVISAS Y LIBCURL", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)