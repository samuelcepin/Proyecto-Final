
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

    fuente = SQLITE / "sqlite3.c"
    encabezado = SQLITE / "sqlite3.h"

    if not fuente.is_file() or not encabezado.is_file():
        raise FileNotFoundError(
            "Faltan sqlite/sqlite3.c y sqlite/sqlite3.h"
        )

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

    # No utilizar la base de datos personal en las pruebas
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


def leerMovimientos(directorio):

    ruta = Path(directorio) / "finanzas.db"

    with closing(sqlite3.connect(ruta)) as conexion:

        return conexion.execute(
            "SELECT id, tipo, fecha, descripcion, categoria, monto_centavos "
            "FROM movimientos ORDER BY id"
        ).fetchall()


class PruebasFinancieras(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        BUILD.mkdir(exist_ok=True)

        # Compilar la biblioteca SQLite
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

    # ==========================================
    # PRUEBAS DEL MENU PRINCIPAL
    # ==========================================

    def test_menu_principal(self):

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            ejecutar("0\n")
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

                self.assertIn(
                    mensaje,
                    ejecutar(opcion + "\n0\n")
                )

    def test_opciones_invalidas(self):

        for opcion in ["7", "8", "9"]:

            with self.subTest(opcion=opcion):

                self.assertIn(
                    "Opcion invalida",
                    ejecutar(opcion + "\n0\n")
                )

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

        self.assertIn(
            "Gracias por utilizar el sistema.",
            ejecutar("0\n")
        )

    def test_fin_de_entrada(self):

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            ejecutar("")
        )

    # ==========================================
    # PRUEBAS DE ESTRUCTURAS Y VALIDACIONES
    # ==========================================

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

    # ==========================================
    # PRUEBAS DEL REGISTRO DE INGRESOS
    # ==========================================

    def test_registrar_ingreso(self):

        salida = ejecutar(
            "1\n"
            "05/12/2026\n"
            "Salario\n"
            "25000.50\n"
            "0\n"
        )

        mensajes = [
            "Ingreso registrado correctamente.",
            "ID: 1\n",
            "Fecha: 05/12/2026",
            "Descripcion: Salario",
            "Monto: RD$ 25000.50",
            "Movimientos registrados: 1\n"
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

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
        self.assertEqual(salida.count("Descripcion invalida"), 3)
        self.assertEqual(salida.count("Monto invalido"), 3)

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            1
        )

        self.assertIn("Monto: RD$ 1500.75", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_varios_ingresos(self):

        salida = ejecutar(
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

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            2
        )

        mensajes = [
            "ID: 1\n",
            "ID: 2\n",
            "Monto: RD$ 25000.00",
            "Monto: RD$ 1500.25",
            "Movimientos registrados: 2\n"
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

    def test_ingreso_incompleto(self):

        salida = ejecutar(
            "1\n"
            "05/12/2026\n"
            "Salario\n"
        )

        self.assertNotIn(
            "Ingreso registrado correctamente.",
            salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.",
            salida
        )

    # ==========================================
    # PRUEBAS DEL REGISTRO DE GASTOS
    # ==========================================

    def test_registrar_gasto(self):

        salida = ejecutar(
            "2\n"
            "05/12/2026\n"
            "Compra de alimentos\n"
            "Alimentacion\n"
            "1500.50\n"
            "0\n"
        )

        mensajes = [
            "Gasto registrado correctamente.",
            "ID: 1\n",
            "Fecha: 05/12/2026",
            "Descripcion: Compra de alimentos",
            "Categoria: Alimentacion",
            "Monto: RD$ 1500.50",
            "Movimientos registrados: 1\n"
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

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
        self.assertEqual(salida.count("Descripcion invalida"), 1)
        self.assertEqual(salida.count("Categoria invalida"), 4)
        self.assertEqual(salida.count("Monto invalido"), 3)

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            1
        )

        self.assertIn("Categoria: Alimentacion", salida)
        self.assertIn("Monto: RD$ 250.75", salida)
        self.assertIn("Movimientos registrados: 1\n", salida)

    def test_varios_gastos(self):

        salida = ejecutar(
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

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            2
        )

        mensajes = [
            "ID: 1\n",
            "ID: 2\n",
            "Categoria: Alimentacion",
            "Categoria: Transporte",
            "Monto: RD$ 500.00",
            "Monto: RD$ 100.00",
            "Movimientos registrados: 2\n"
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

    def test_gasto_incompleto(self):

        salida = ejecutar(
            "2\n"
            "05/12/2026\n"
            "Compra\n"
            "Alimentacion\n"
        )

        self.assertNotIn(
            "Gasto registrado correctamente.",
            salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.",
            salida
        )

    def test_movimientos_combinados(self):

        salida = ejecutar(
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

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."),
            2
        )

        self.assertEqual(
            salida.count("Gasto registrado correctamente."),
            1
        )

        mensajes = [
            "ID: 1\n",
            "ID: 2\n",
            "ID: 3\n",
            "Movimientos registrados: 3\n"
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

    # ==========================================
    # PRUEBAS DE SQLITE
    # ==========================================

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

                self.assertEqual(
                    [columna[1] for columna in columnas],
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
                self.assertEqual(columnas[-1][2], "INTEGER")

    def test_reapertura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            salida = ejecutar("0\n", temporal)

            self.assertIn(
                "Base de datos inicializada correctamente.",
                salida
            )

            self.assertEqual(
                leerMovimientos(temporal),
                []
            )

    def test_error_apertura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            (Path(temporal) / "finanzas.db").mkdir()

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

    # ==========================================
    # PRUEBAS DE ALMACENAMIENTO PERMANENTE
    # ==========================================

    def test_guardar_ingreso_sqlite(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                "1\n"
                "05/12/2026\n"
                "Salario\n"
                "25000.50\n"
                "0\n",
                temporal
            )

            self.assertEqual(
                leerMovimientos(temporal),
                [
                    (
                        1,
                        1,
                        "2026-12-05",
                        "Salario",
                        "Ingresos",
                        2500050
                    )
                ]
            )

    def test_guardar_gasto_sqlite(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                "2\n"
                "05/12/2026\n"
                "Compra\n"
                "Alimentacion\n"
                "1500.50\n"
                "0\n",
                temporal
            )

            self.assertEqual(
                leerMovimientos(temporal),
                [
                    (
                        1,
                        2,
                        "2026-12-05",
                        "Compra",
                        "Alimentacion",
                        150050
                    )
                ]
            )

    def test_persistencia_y_recuperacion(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                "1\n"
                "01/12/2026\n"
                "Salario\n"
                "25000\n"
                "2\n"
                "05/12/2026\n"
                "Compra\n"
                "Alimentacion\n"
                "500\n"
                "0\n",
                temporal
            )

            antes = leerMovimientos(temporal)

            salida = ejecutar("0\n", temporal)

            self.assertIn(
                "Movimientos recuperados: 2\n",
                salida
            )

            self.assertEqual(
                leerMovimientos(temporal),
                antes
            )

            self.assertEqual(len(antes), 2)

    def test_id_entre_sesiones(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                "1\n"
                "01/12/2026\n"
                "Salario\n"
                "25000\n"
                "0\n",
                temporal
            )

            salida = ejecutar(
                "2\n"
                "05/12/2026\n"
                "Compra\n"
                "Alimentacion\n"
                "500\n"
                "0\n",
                temporal
            )

            self.assertIn("Movimientos recuperados: 1\n", salida)
            self.assertIn("ID: 2\n", salida)
            self.assertIn("Movimientos registrados: 2\n", salida)

            self.assertEqual(
                [fila[0] for fila in leerMovimientos(temporal)],
                [1, 2]
            )

    def test_no_guardar_registro_incompleto(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                "1\n"
                "05/12/2026\n"
                "Salario\n",
                temporal
            )

            ejecutar(
                "2\n"
                "05/12/2026\n"
                "Compra\n"
                "Alimentacion\n",
                temporal
            )

            self.assertEqual(
                leerMovimientos(temporal),
                []
            )

    def test_texto_con_comillas(self):

        with tempfile.TemporaryDirectory() as temporal:

            descripcion = "Pago de O'Brien; SELECT 1;"

            ejecutar(
                "1\n05/12/2026\n"
                + descripcion
                + "\n50\n0\n",
                temporal
            )

            self.assertEqual(
                leerMovimientos(temporal)[0][3],
                descripcion
            )

            self.assertIn(
                "Movimientos recuperados: 1\n",
                ejecutar("0\n", temporal)
            )

    def test_error_guardado_no_modifica_contador(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            ruta = Path(temporal) / "finanzas.db"

            with closing(sqlite3.connect(ruta)) as conexion:

                # Provocar un fallo controlado en INSERT
                conexion.execute(
                    "CREATE TRIGGER rechazar_gasto "
                    "BEFORE INSERT ON movimientos "
                    "WHEN NEW.tipo = 2 BEGIN "
                    "SELECT RAISE(ABORT, 'Fallo de prueba'); END;"
                )

                conexion.commit()

            salida = ejecutar(
                "2\n"
                "05/12/2026\n"
                "Compra\n"
                "Alimentacion\n"
                "500\n"
                "1\n"
                "05/12/2026\n"
                "Salario\n"
                "1000\n"
                "0\n",
                temporal
            )

            self.assertIn(
                "No se pudo guardar el movimiento.",
                salida
            )

            self.assertNotIn(
                "Gasto registrado correctamente.",
                salida
            )

            self.assertIn(
                "Movimientos registrados: 1\n",
                salida
            )

            self.assertEqual(
                leerMovimientos(temporal),
                [
                    (
                        1,
                        1,
                        "2026-12-05",
                        "Salario",
                        "Ingresos",
                        100000
                    )
                ]
            )

    def test_capacidad_de_movimientos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            ruta = Path(temporal) / "finanzas.db"

            with closing(sqlite3.connect(ruta)) as conexion:

                conexion.executemany(
                    "INSERT INTO movimientos "
                    "(tipo, fecha, descripcion, categoria, monto_centavos) "
                    "VALUES (?, ?, ?, ?, ?)",
                    [
                        (1, "2026-12-05", "Prueba", "Ingresos", 100)
                    ] * 1000
                )

                conexion.commit()

            salida = ejecutar("1\n0\n", temporal)

            self.assertIn(
                "Movimientos recuperados: 1000\n",
                salida
            )

            self.assertIn(
                "Capacidad de movimientos alcanzada.",
                salida
            )

            self.assertEqual(
                len(leerMovimientos(temporal)),
                1000
            )


if __name__ == "__main__":

    print("==========================================", flush=True)
    print("     SISTEMA DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)
