

import subprocess
import unittest
import sqlite3
import tempfile

from pathlib import Path
from contextlib import closing

# Rutas del proyecto
RAIZ = Path(__file__).resolve().parent.parent
BUILD = RAIZ / "build"
SQLITE = RAIZ / "sqlite"

PROGRAMA = BUILD / "finanzas.exe"
PRUEBA_MODELO = BUILD / "prueba_modelo.exe"
PRUEBA_VALIDACIONES = BUILD / "prueba_validaciones.exe"

SQLITE_OBJ = BUILD / "sqlite3.o"

def compilar_sqlite():
    """Compila la biblioteca externa de SQLite."""

    fuente = SQLITE / "sqlite3.c"
    encabezado = SQLITE / "sqlite3.h"

    if not fuente.is_file() or not encabezado.is_file():
        raise FileNotFoundError(
            "Faltan sqlite/sqlite3.c y sqlite/sqlite3.h"
        )

    # Evitar recompilar SQLite si no ha cambiado
    if SQLITE_OBJ.exists():
        ultima_modificacion = max(
            fuente.stat().st_mtime,
            encabezado.stat().st_mtime
        )

        if SQLITE_OBJ.stat().st_mtime >= ultima_modificacion:
            return

    print("Compilando biblioteca SQLite...", flush=True)

    subprocess.run(
        [
            "gcc",
            "-DSQLITE_OMIT_LOAD_EXTENSION",
            "-c",
            str(fuente),
            "-o",
            str(SQLITE_OBJ)
        ],
        cwd=RAIZ,
        check=True,
        timeout=180
    )

def compilar(archivo, ejecutable, *archivos_adicionales):
    """Compila uno o varios archivos C mediante GCC."""

    subprocess.run(
        [
            "gcc",
            "-std=c11",
            "-Wall",
            "-Wextra",
            "-I",
            str(SQLITE),
            str(archivo),
            *[str(a) for a in archivos_adicionales],
            "-o",
            str(ejecutable)
        ],
        cwd=RAIZ,
        check=True,
        timeout=60
    )

def ejecutar(entradas, directorio=None):
    """Ejecuta el programa en un entorno de prueba."""

    if directorio is None:

        with tempfile.TemporaryDirectory() as temporal:
            return ejecutar(entradas, temporal)

    resultado = subprocess.run(
        [str(PROGRAMA)],
        input=entradas,
        capture_output=True,
        text=True,
        cwd=directorio,
        timeout=10,
        check=True
    )

    return resultado.stdout

class PruebasFinancieras(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        BUILD.mkdir(exist_ok=True)

        # Compilar SQLite
        compilar_sqlite()

        # Compilar el programa principal
        compilar(
            RAIZ / "main.c",
            PROGRAMA,
            RAIZ / "movimientos.c",
            RAIZ / "validaciones.c",
            RAIZ / "database.c",
            SQLITE_OBJ
        )

        # Compilar la prueba de estructuras
        compilar(
            RAIZ / "pruebas" / "test_modelo.c",
            PRUEBA_MODELO
        )

        # Compilar la prueba de validaciones
        compilar(
            RAIZ / "pruebas" / "test_validaciones.c",
            PRUEBA_VALIDACIONES,
            RAIZ / "validaciones.c"
        )

    # PRUEBAS DEL MENU PRINCIPAL

    def test_menu_principal(self):

        salida = ejecutar("0\n")

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            salida
        )

    def test_opciones_validas(self):

        opciones = {
            "3": "Reporte semanal.",
            "4": "Reporte mensual.",
            "5": "Estadisticas financieras.",
            "6": "Configuracion del limite mensual."
        }

        for opcion, mensaje in opciones.items():

            with self.subTest(opcion=opcion):

                salida = ejecutar(opcion + "\n0\n")
                self.assertIn(mensaje, salida)

    def test_opciones_invalidas(self):

        for opcion in ["7", "8", "9"]:

            with self.subTest(opcion=opcion):

                salida = ejecutar(opcion + "\n0\n")
                self.assertIn("Opcion invalida", salida)

    def test_entradas_invalidas(self):

        entradas = [
            "abc",
            "12",
            "1x",
            "-1",
            "",
            "9" * 40
        ]

        for entrada in entradas:

            with self.subTest(entrada=entrada):

                salida = ejecutar(entrada + "\n0\n")

                self.assertIn("Entrada invalida", salida)

                self.assertIn(
                    "Gracias por utilizar el sistema.",
                    salida
                )

    def test_salida_del_programa(self):

        salida = ejecutar("0\n")

        self.assertIn(
            "Gracias por utilizar el sistema.",
            salida
        )

    def test_fin_de_entrada(self):

        salida = ejecutar("")

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            salida
        )

    # PRUEBAS DE ESTRUCTURAS Y VALIDACIONES

    def test_estructuras_de_datos(self):

        resultado = subprocess.run(
            [str(PRUEBA_MODELO)],
            capture_output=True,
            text=True,
            cwd=RAIZ,
            timeout=5,
            check=True
        )

        self.assertIn(
            "Prueba de estructuras completada correctamente.",
            resultado.stdout
        )

    def test_validaciones(self):

        resultado = subprocess.run(
            [str(PRUEBA_VALIDACIONES)],
            capture_output=True,
            text=True,
            cwd=RAIZ,
            timeout=5,
            check=True
        )

        self.assertIn(
            "Pruebas de validaciones completadas correctamente.",
            resultado.stdout
        )

    # PRUEBAS DEL REGISTRO DE INGRESOS

    def test_registrar_ingreso(self):

        entrada = (
            "1\n"
            "05/12/2026\n"
            "Salario\n"
            "25000.50\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertIn(
            "Ingreso registrado correctamente.",
            salida
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("Fecha: 05/12/2026", salida)
        self.assertIn("Descripcion: Salario", salida)
        self.assertIn("Monto: RD$ 25000.50", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_ingreso_datos_invalidos(self):

        entrada = (
            "1\n"
            "31/02/2026\n"
            "29/02/2026\n"
            "05/12/2026\n"
            "\n"
            "   \n"
            + "a" * 300 + "\n"
            "Trabajo adicional\n"
            "-100\n"
            "0\n"
            "12.345\n"
            "1500,75\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Fecha invalida"), 2)

        self.assertEqual(
            salida.count("Descripcion invalida"), 3
        )

        self.assertEqual(salida.count("Monto invalido"), 3)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            1
        )

        self.assertIn("Monto: RD$ 1500.75", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_varios_ingresos(self):

        entrada = (
            "1\n"
            "01/12/2026\n"
            "Salario\n"
            "25000\n"
            "1\n"
            "05/12/2026\n"
            "Trabajo adicional\n"
            "1500.25\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            2
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("ID: 2\n", salida)
        self.assertIn("Monto: RD$ 25000.00", salida)
        self.assertIn("Monto: RD$ 1500.25", salida)
        self.assertIn("Movimientos registrados: 2\n", salida)

    def test_ingreso_incompleto(self):

        entrada = (
            "1\n"
            "05/12/2026\n"
            "Salario\n"
        )

        salida = ejecutar(entrada)

        self.assertNotIn(
            "Ingreso registrado correctamente.",
            salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.",
            salida
        )

    # PRUEBAS DEL REGISTRO DE GASTOS

    def test_registrar_gasto(self):

        entrada = (
            "2\n"
            "05/12/2026\n"
            "Compra de alimentos\n"
            "Alimentacion\n"
            "1500.50\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertIn(
            "Gasto registrado correctamente.",
            salida
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("Fecha: 05/12/2026", salida)
        self.assertIn("Descripcion: Compra de alimentos", salida)
        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Monto: RD$ 1500.50", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_gasto_datos_invalidos(self):

        entrada = (
            "2\n"
            "31/02/2026\n"
            "05/12/2026\n"
            "\n"
            "Compra\n"
            "\n"
            "   \n"
            + "a" * 40 + "\n"
            + "b" * 300 + "\n"
            "Alimentacion\n"
            "0\n"
            "-50\n"
            "12.345\n"
            "250,75\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Fecha invalida"), 1)

        self.assertEqual(
            salida.count("Descripcion invalida"), 1
        )

        self.assertEqual(
            salida.count("Categoria invalida"), 4
        )

        self.assertEqual(salida.count("Monto invalido"), 3)

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            1
        )

        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Monto: RD$ 250.75", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_varios_gastos(self):

        entrada = (
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
            "500\n"
            "2\n"
            "06/12/2026\n"
            "Pasaje\n"
            "Transporte\n"
            "100\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            2
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("ID: 2\n", salida)
        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Categoria: Transporte", salida)
        self.assertIn("Monto: RD$ 500.00", salida)
        self.assertIn("Monto: RD$ 100.00", salida)
        self.assertIn("Movimientos registrados: 2\n", salida)

    def test_gasto_incompleto(self):

        entrada = (
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
        )

        salida = ejecutar(entrada)

        self.assertNotIn(
            "Gasto registrado correctamente.",
            salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.",
            salida
        )

    # PRUEBA DE MOVIMIENTOS COMBINADOS

    def test_movimientos_combinados(self):

        entrada = (
            "1\n"
            "01/12/2026\n"
            "Salario\n"
            "25000\n"
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
            "500\n"
            "1\n"
            "06/12/2026\n"
            "Trabajo adicional\n"
            "1000\n"
            "0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            2
        )

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            1
        )

        self.assertIn("ID: 1\n", salida)
        self.assertIn("ID: 2\n", salida)
        self.assertIn("ID: 3\n", salida)
        self.assertIn("Movimientos registrados: 3\n", salida)

    # NUEVAS PRUEBAS DE SQLITE

    def test_creacion_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            salida = ejecutar("0\n", temporal)

            self.assertIn(
                "Base de datos inicializada correctamente.",
                salida
            )

            ruta = Path(temporal) / "finanzas.db"

            self.assertTrue(ruta.is_file())
            self.assertGreater(ruta.stat().st_size, 0)

    def test_estructura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            ruta = Path(temporal) / "finanzas.db"

            with closing(sqlite3.connect(ruta)) as conexion:

                columnas = conexion.execute(
                    "PRAGMA table_info(movimientos)"
                ).fetchall()

                nombres = [columna[1] for columna in columnas]

                self.assertEqual(
                    nombres,
                    [
                        "id",
                        "tipo",
                        "fecha",
                        "descripcion",
                        "categoria",
                        "monto_centavos"
                    ]
                )

                self.assertEqual(columnas[0][5], 1)

                self.assertEqual(
                    columnas[-1][2],
                    "INTEGER"
                )

    def test_reapertura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            salida = ejecutar("0\n", temporal)

            self.assertIn(
                "Base de datos inicializada correctamente.",
                salida
            )

            ruta = Path(temporal) / "finanzas.db"

            with closing(sqlite3.connect(ruta)) as conexion:

                resultado = conexion.execute(
                    "SELECT COUNT(*) FROM movimientos"
                ).fetchone()

                self.assertEqual(resultado[0], 0)

    def test_error_apertura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            # Crear una carpeta con el nombre de la base
            # para provocar un error de apertura.
            ruta = Path(temporal) / "finanzas.db"
            ruta.mkdir()

            resultado = subprocess.run(
                [str(PROGRAMA)],
                input="0\n",
                capture_output=True,
                text=True,
                cwd=temporal,
                timeout=10
            )

            self.assertNotEqual(resultado.returncode, 0)

            self.assertIn(
                "Error al abrir la base de datos",
                resultado.stderr
            )

            self.assertNotIn(
                "SISTEMA DE GESTION FINANCIERA PERSONAL",
                resultado.stdout
            )

if __name__ == "__main__":

    print("==========================================", flush=True)
    print("     SISTEMA DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)