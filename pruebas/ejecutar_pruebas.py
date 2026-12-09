import subprocess
import unittest
import sqlite3
import tempfile
from pathlib import Path
from contextlib import closing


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
        raise FileNotFoundError("Faltan sqlite/sqlite3.c y sqlite/sqlite3.h")

    if SQLITE_OBJ.exists():
        ultima_modificacion = max(
            fuente.stat().st_mtime,
            encabezado.stat().st_mtime
        )

        if SQLITE_OBJ.stat().st_mtime >= ultima_modificacion:
            return

    print("Compilando biblioteca SQLite...", flush=True)

    subprocess.run(
        ["gcc", "-DSQLITE_OMIT_LOAD_EXTENSION", "-c",
         str(fuente), "-o", str(SQLITE_OBJ)],
        cwd=RAIZ, check=True, timeout=180
    )


def compilar(archivo, ejecutable, *archivos_adicionales):

    subprocess.run(
        ["gcc", "-std=c11", "-Wall", "-Wextra", "-I", str(SQLITE),
         str(archivo), *[str(a) for a in archivos_adicionales],
         "-o", str(ejecutable)],
        cwd=RAIZ, check=True, timeout=60
    )


def ejecutar(entradas, directorio=None):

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


def leerLimites(directorio):

    ruta = Path(directorio) / "finanzas.db"

    with closing(sqlite3.connect(ruta)) as conexion:
        return conexion.execute(
            "SELECT mes, anio, limite_centavos "
            "FROM limites_mensuales ORDER BY anio, mes"
        ).fetchall()


def ingreso(fecha, descripcion, monto):
    return f"1\n{fecha}\n{descripcion}\n{monto}\n"


def gasto(fecha, descripcion, categoria, monto):
    return f"2\n{fecha}\n{descripcion}\n{categoria}\n{monto}\n"


def limite(mes, anio, monto):
    return f"6\n{mes}\n{anio}\n{monto}\n"


class PruebasFinancieras(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        BUILD.mkdir(exist_ok=True)

        compilar_sqlite()

        compilar(
            RAIZ / "src" / "main.c",
            PROGRAMA,
            RAIZ / "src" / "movimientos.c",
            RAIZ / "src" / "validaciones.c",
            RAIZ / "src" / "database.c",
            RAIZ / "src" / "resumen.c",
            RAIZ / "src" / "dias.c",
            RAIZ / "src" / "limites.c",
            SQLITE_OBJ
        )

        compilar(
            RAIZ / "pruebas" / "test_modelo.c",
            PRUEBA_MODELO
        )

        compilar(
            RAIZ / "pruebas" / "test_validaciones.c",
            PRUEBA_VALIDACIONES,
            RAIZ / "src" / "validaciones.c"
        )

    def comprobar_mensajes(self, salida, mensajes):

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

    # PRUEBAS DEL MENU PRINCIPAL

    def test_menu_principal(self):

        self.assertIn(
            "SISTEMA DE GESTION FINANCIERA PERSONAL",
            ejecutar("0\n")
        )

    def test_opciones_validas(self):

        salida = ejecutar("6\n0\n0\n")

        self.comprobar_mensajes(salida, [
            "CONFIGURACION DEL LIMITE MENSUAL",
            "Configuracion cancelada.",
            "Gracias por utilizar el sistema."
        ])

    def test_opciones_invalidas(self):

        for opcion in ["10", "99", "100"]:
            with self.subTest(opcion=opcion):
                self.assertIn(
                    "Entrada invalida",
                    ejecutar(opcion + "\n0\n")
                )

    def test_entradas_invalidas(self):

        for entrada in ["abc", "12", "1x", "-1", "", "9" * 40]:
            with self.subTest(entrada=entrada):
                salida = ejecutar(entrada + "\n0\n")

                self.comprobar_mensajes(salida, [
                    "Entrada invalida",
                    "Gracias por utilizar el sistema."
                ])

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

    # PRUEBAS DE INGRESOS

    def test_registrar_ingreso(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Salario", "25000.50") + "0\n"
        )

        self.comprobar_mensajes(salida, [
            "Ingreso registrado correctamente.",
            "ID: 1\n",
            "Fecha: 05/12/2026",
            "Descripcion: Salario",
            "Monto: RD$ 25000.50",
            "Movimientos registrados: 1\n"
        ])

    def test_ingreso_datos_invalidos(self):

        entrada = (
            "1\n31/02/2026\n29/02/2026\n05/12/2026\n\n   \n"
            + "a" * 300
            + "\nTrabajo adicional\n-100\n0\n12.345\n1500,75\n0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Fecha invalida"), 2)
        self.assertEqual(salida.count("Descripcion invalida"), 3)
        self.assertEqual(salida.count("Monto invalido"), 3)
        self.assertEqual(
            salida.count("Ingreso registrado correctamente."), 1
        )

        self.comprobar_mensajes(salida, [
            "Monto: RD$ 1500.75",
            "Movimientos registrados: 1\n"
        ])

    def test_varios_ingresos(self):

        salida = ejecutar(
            ingreso("01/12/2026", "Salario", "25000")
            + ingreso("05/12/2026", "Trabajo adicional", "1500.25")
            + "0\n"
        )

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."), 2
        )

        self.comprobar_mensajes(salida, [
            "ID: 1\n", "ID: 2\n",
            "Monto: RD$ 25000.00",
            "Monto: RD$ 1500.25",
            "Movimientos registrados: 2\n"
        ])

    def test_ingreso_incompleto(self):

        salida = ejecutar("1\n05/12/2026\nSalario\n")

        self.assertNotIn(
            "Ingreso registrado correctamente.", salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.", salida
        )

    # PRUEBAS DE GASTOS

    def test_registrar_gasto(self):

        salida = ejecutar(
            gasto("05/12/2026", "Compra de alimentos",
                  "Alimentacion", "1500.50")
            + "0\n"
        )

        self.comprobar_mensajes(salida, [
            "Gasto registrado correctamente.",
            "ID: 1\n",
            "Fecha: 05/12/2026",
            "Descripcion: Compra de alimentos",
            "Categoria: Alimentacion",
            "Monto: RD$ 1500.50",
            "Movimientos registrados: 1\n"
        ])

    def test_gasto_datos_invalidos(self):

        entrada = (
            "2\n31/02/2026\n05/12/2026\n\nCompra\n\n   \n"
            + "a" * 40 + "\n"
            + "b" * 300
            + "\nAlimentacion\n0\n-50\n12.345\n250,75\n0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Fecha invalida"), 1)
        self.assertEqual(salida.count("Descripcion invalida"), 1)
        self.assertEqual(salida.count("Categoria invalida"), 4)
        self.assertEqual(salida.count("Monto invalido"), 3)
        self.assertEqual(
            salida.count("Gasto registrado correctamente."), 1
        )

        self.comprobar_mensajes(salida, [
            "Categoria: Alimentacion",
            "Monto: RD$ 250.75",
            "Movimientos registrados: 1\n"
        ])

    def test_varios_gastos(self):

        salida = ejecutar(
            gasto("05/12/2026", "Compra", "Alimentacion", "500")
            + gasto("06/12/2026", "Pasaje", "Transporte", "100")
            + "0\n"
        )

        self.assertEqual(
            salida.count("Gasto registrado correctamente."), 2
        )

        self.comprobar_mensajes(salida, [
            "ID: 1\n", "ID: 2\n",
            "Categoria: Alimentacion",
            "Categoria: Transporte",
            "Monto: RD$ 500.00",
            "Monto: RD$ 100.00",
            "Movimientos registrados: 2\n"
        ])

    def test_gasto_incompleto(self):

        salida = ejecutar("2\n05/12/2026\nCompra\nAlimentacion\n")

        self.assertNotIn(
            "Gasto registrado correctamente.", salida
        )

        self.assertIn(
            "Registro cancelado por fin de entrada.", salida
        )

    def test_movimientos_combinados(self):

        salida = ejecutar(
            ingreso("01/12/2026", "Salario", "25000")
            + gasto("05/12/2026", "Compra", "Alimentacion", "500")
            + ingreso("06/12/2026", "Trabajo adicional", "1000")
            + "0\n"
        )

        self.assertEqual(
            salida.count("Ingreso registrado correctamente."), 2
        )

        self.assertEqual(
            salida.count("Gasto registrado correctamente."), 1
        )

        self.comprobar_mensajes(salida, [
            "ID: 1\n", "ID: 2\n", "ID: 3\n",
            "Movimientos registrados: 3\n"
        ])

    # PRUEBAS DE SQLITE

    def test_creacion_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            salida = ejecutar("0\n", temporal)

            self.assertIn(
                "Base de datos inicializada correctamente.", salida
            )

            ruta = Path(temporal) / "finanzas.db"

            self.assertTrue(ruta.is_file())
            self.assertGreater(ruta.stat().st_size, 0)

    def test_estructura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            with closing(
                sqlite3.connect(Path(temporal) / "finanzas.db")
            ) as conexion:

                columnas = conexion.execute(
                    "PRAGMA table_info(movimientos)"
                ).fetchall()

                self.assertEqual(
                    [columna[1] for columna in columnas],
                    ["id", "tipo", "fecha", "descripcion",
                     "categoria", "monto_centavos"]
                )

                self.assertEqual(columnas[0][5], 1)
                self.assertEqual(columnas[-1][2], "INTEGER")

    def test_reapertura_base_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)
            salida = ejecutar("0\n", temporal)

            self.assertIn(
                "Base de datos inicializada correctamente.", salida
            )

            self.assertEqual(leerMovimientos(temporal), [])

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
                "Error al abrir la base de datos", resultado.stderr
            )

            self.assertNotIn(
                "SISTEMA DE GESTION FINANCIERA PERSONAL",
                resultado.stdout
            )

    # PRUEBAS DE ALMACENAMIENTO PERMANENTE

    def test_guardar_ingreso_sqlite(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("05/12/2026", "Salario", "25000.50")
                + "0\n", temporal
            )

            self.assertEqual(
                leerMovimientos(temporal),
                [(1, 1, "2026-12-05", "Salario", "Ingresos", 2500050)]
            )

    def test_guardar_gasto_sqlite(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                gasto("05/12/2026", "Compra", "Alimentacion", "1500.50")
                + "0\n", temporal
            )

            self.assertEqual(
                leerMovimientos(temporal),
                [(1, 2, "2026-12-05", "Compra", "Alimentacion", 150050)]
            )

    def test_persistencia_y_recuperacion(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("01/12/2026", "Salario", "25000")
                + gasto("05/12/2026", "Compra", "Alimentacion", "500")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("0\n", temporal)

            self.assertIn("Movimientos recuperados: 2\n", salida)
            self.assertEqual(leerMovimientos(temporal), antes)
            self.assertEqual(len(antes), 2)

    def test_id_entre_sesiones(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("01/12/2026", "Salario", "25000")
                + "0\n", temporal
            )

            salida = ejecutar(
                gasto("05/12/2026", "Compra", "Alimentacion", "500")
                + "0\n", temporal
            )

            self.comprobar_mensajes(salida, [
                "Movimientos recuperados: 1\n",
                "ID: 2\n",
                "Movimientos registrados: 2\n"
            ])

            self.assertEqual(
                [fila[0] for fila in leerMovimientos(temporal)],
                [1, 2]
            )

    def test_no_guardar_registro_incompleto(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("1\n05/12/2026\nSalario\n", temporal)

            ejecutar(
                "2\n05/12/2026\nCompra\nAlimentacion\n",
                temporal
            )

            self.assertEqual(leerMovimientos(temporal), [])

    def test_texto_con_comillas(self):

        with tempfile.TemporaryDirectory() as temporal:

            descripcion = "Pago de O'Brien; SELECT 1;"

            ejecutar(
                ingreso("05/12/2026", descripcion, "50")
                + "0\n", temporal
            )

            self.assertEqual(
                leerMovimientos(temporal)[0][3], descripcion
            )

            self.assertIn(
                "Movimientos recuperados: 1\n",
                ejecutar("0\n", temporal)
            )

    def test_error_guardado_no_modifica_contador(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            with closing(
                sqlite3.connect(Path(temporal) / "finanzas.db")
            ) as conexion:

                conexion.execute(
                    "CREATE TRIGGER rechazar_gasto "
                    "BEFORE INSERT ON movimientos "
                    "WHEN NEW.tipo = 2 BEGIN "
                    "SELECT RAISE(ABORT, 'Fallo de prueba'); END;"
                )

                conexion.commit()

            salida = ejecutar(
                gasto("05/12/2026", "Compra", "Alimentacion", "500")
                + ingreso("05/12/2026", "Salario", "1000")
                + "0\n", temporal
            )

            self.assertIn("No se pudo guardar el movimiento.", salida)
            self.assertNotIn("Gasto registrado correctamente.", salida)
            self.assertIn("Movimientos registrados: 1\n", salida)

            self.assertEqual(
                leerMovimientos(temporal),
                [(1, 1, "2026-12-05", "Salario", "Ingresos", 100000)]
            )

    def test_capacidad_de_movimientos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            with closing(
                sqlite3.connect(Path(temporal) / "finanzas.db")
            ) as conexion:

                conexion.executemany(
                    "INSERT INTO movimientos "
                    "(tipo, fecha, descripcion, categoria, monto_centavos) "
                    "VALUES (?, ?, ?, ?, ?)",
                    [(1, "2026-12-05", "Prueba", "Ingresos", 100)] * 1000
                )

                conexion.commit()

            salida = ejecutar("1\n0\n", temporal)

            self.comprobar_mensajes(salida, [
                "Movimientos recuperados: 1000\n",
                "Capacidad de movimientos alcanzada."
            ])

            self.assertEqual(len(leerMovimientos(temporal)), 1000)

    # PRUEBAS DEL HISTORIAL

    def test_historial_vacio(self):

        for opcion in ["7", "8", "9"]:
            with self.subTest(opcion=opcion):
                self.assertIn(
                    "No hay movimientos registrados.",
                    ejecutar(opcion + "\n0\n")
                )

    def test_formato_monetario_historial(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Salario", "25000")
            + gasto("06/12/2026", "Compra", "Alimentacion", "500.05")
            + ingreso("06/12/2026", "Extra", "0.01")
            + "7\n0\n"
        )

        historial = salida.split("HISTORIAL FINANCIERO", 1)[1]

        for monto in ["25000.00", "500.05", "0.01"]:
            self.assertIn("Monto: RD$ " + monto + "\n", historial)

        self.assertIn("Total de movimientos: 3\n", historial)

    def test_historial_recuperado(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("05/12/2026", "Salario", "25000")
                + gasto("06/12/2026", "Compra", "Alimentacion", "500.05")
                + "0\n", temporal
            )

            salida = ejecutar("7\n0\n", temporal)
            historial = salida.split("HISTORIAL FINANCIERO", 1)[1]

            self.comprobar_mensajes(historial, [
                "ID: 1\nTipo: Ingreso\n",
                "ID: 2\nTipo: Gasto\n",
                "Categoria: Alimentacion\n",
                "Monto: RD$ 500.05\n"
            ])

    # PRUEBAS DE BUSQUEDA

    def test_busqueda_id_existente(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Salario", "100")
            + gasto("06/12/2026", "Compra", "Alimentacion", "500.05")
            + "8\n2\n0\n"
        )

        encontrado = salida.split("MOVIMIENTO ENCONTRADO", 1)[1]

        self.assertIn("ID: 2\nTipo: Gasto\n", encontrado)
        self.assertIn("Monto: RD$ 500.05\n", encontrado)
        self.assertNotIn("ID: 1\n", encontrado)

    def test_busqueda_id_inexistente(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Salario", "100")
            + "8\n99\n0\n"
        )

        self.assertIn(
            "No se encontro el movimiento con ID 99.", salida
        )

        self.assertNotIn("MOVIMIENTO ENCONTRADO", salida)

    def test_busqueda_id_invalido(self):

        for id_invalido in [
            "abc", "-1", "0", "1x", "", "9" * 25, "9" * 80
        ]:
            with self.subTest(id=id_invalido):

                salida = ejecutar(
                    ingreso("05/12/2026", "Salario", "100")
                    + "8\n" + id_invalido + "\n0\n"
                )

                self.comprobar_mensajes(salida, [
                    "ID invalido.",
                    "Gracias por utilizar el sistema."
                ])

    # PRUEBAS DE ORDENAMIENTO

    def test_ordenamiento_cronologico(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Salario", "100")
            + gasto("31/12/2025", "Compra", "Alimentacion", "500")
            + ingreso("01/11/2026", "Extra", "200")
            + gasto("01/11/2026", "Pasaje", "Transporte", "50")
            + "9\n0\n"
        )

        historial = salida.split("HISTORIAL ORDENADO POR FECHA", 1)[1]

        ids = [
            linea for linea in historial.splitlines()
            if linea.startswith("ID: ")
        ]

        self.assertEqual(ids, ["ID: 2", "ID: 3", "ID: 4", "ID: 1"])

    def test_ordenamiento_no_modifica_datos(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("05/12/2026", "Salario", "100")
                + gasto("01/12/2026", "Compra", "Alimentacion", "500")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("9\n7\n0\n", temporal)

            historial = salida.split("HISTORIAL FINANCIERO", 1)[1]

            ids = [
                linea for linea in historial.splitlines()
                if linea.startswith("ID: ")
            ]

            self.assertEqual(ids, ["ID: 1", "ID: 2"])
            self.assertEqual(leerMovimientos(temporal), antes)

    # PRUEBAS DEL RESUMEN FINANCIERO

    def comprobar_resumen(self, salida, ingresos, gastos, balance,
                          cantidad_ingresos, cantidad_gastos, estado,
                          titulo="ESTADISTICAS FINANCIERAS"):

        resumen = salida.split(titulo, 1)[1]

        mensajes = [
            f"Total de ingresos: RD$ {ingresos}",
            f"Total de gastos: RD$ {gastos}",
            f"Balance financiero: {balance}",
            f"Cantidad de ingresos: {cantidad_ingresos}",
            f"Cantidad de gastos: {cantidad_gastos}",
            f"Total de movimientos: {cantidad_ingresos + cantidad_gastos}",
            f"Estado financiero: {estado}."
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje + "\n", resumen)

    def test_resumen_vacio(self):

        self.comprobar_resumen(
            ejecutar("5\n0\n"),
            "0.00", "0.00", "RD$ 0.00",
            0, 0, "Equilibrio"
        )

    def test_resumen_positivo(self):

        salida = ejecutar(
            ingreso("01/12/2026", "Salario", "25000")
            + ingreso("02/12/2026", "Extra", "500.05")
            + gasto("03/12/2026", "Compra", "Alimentacion", "1500.50")
            + gasto("04/12/2026", "Pasaje", "Transporte", "100")
            + "5\n0\n"
        )

        self.comprobar_resumen(
            salida,
            "25500.05", "1600.50", "RD$ 23899.55",
            2, 2, "Superavit"
        )

    def test_resumen_negativo(self):

        salida = ejecutar(
            gasto("05/12/2026", "Compra", "Alimentacion", "0.05")
            + "5\n0\n"
        )

        self.comprobar_resumen(
            salida,
            "0.00", "0.05", "-RD$ 0.05",
            0, 1, "Deficit"
        )

    def test_resumen_equilibrio(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Salario", "0.10")
            + ingreso("05/12/2026", "Extra", "0.20")
            + gasto("05/12/2026", "Compra", "Alimentacion", "0.30")
            + "5\n0\n"
        )

        self.comprobar_resumen(
            salida,
            "0.30", "0.30", "RD$ 0.00",
            2, 1, "Equilibrio"
        )

    def test_resumen_recuperado(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("05/12/2026", "Salario", "1000")
                + gasto("06/12/2026", "Compra", "Alimentacion", "500.05")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("5\n0\n", temporal)

            self.comprobar_resumen(
                salida,
                "1000.00", "500.05", "RD$ 499.95",
                1, 1, "Superavit"
            )

            self.assertEqual(leerMovimientos(temporal), antes)

    def test_resumen_montos_grandes(self):

        salida = ejecutar(
            ingreso("05/12/2026", "Ingreso A", "1000000000")
            + ingreso("05/12/2026", "Ingreso B", "1000000000")
            + "5\n0\n"
        )

        self.comprobar_resumen(
            salida,
            "2000000000.00", "0.00", "RD$ 2000000000.00",
            2, 0, "Superavit"
        )

    # PRUEBAS DEL REPORTE SEMANAL

    def test_reporte_semanal_limites(self):

        salida = ejecutar(
            ingreso("06/12/2026", "Ingreso anterior", "999")
            + ingreso("07/12/2026", "Salario", "1000")
            + gasto("13/12/2026", "Compra", "Alimentacion", "250.05")
            + gasto("14/12/2026", "Gasto posterior", "Transporte", "999")
            + "3\n07/12/2026\n0\n"
        )

        self.assertIn("Periodo: 07/12/2026 al 13/12/2026", salida)

        self.comprobar_resumen(
            salida,
            "1000.00", "250.05", "RD$ 749.95",
            1, 1, "Superavit", "REPORTE SEMANAL"
        )

    def test_reporte_semanal_vacio(self):

        salida = ejecutar("3\n07/12/2026\n0\n")

        self.assertIn("No hay movimientos en este periodo.", salida)

        self.comprobar_resumen(
            salida,
            "0.00", "0.00", "RD$ 0.00",
            0, 0, "Equilibrio", "REPORTE SEMANAL"
        )

    def test_reporte_semanal_bisiesto(self):

        salida = ejecutar(
            gasto("29/02/2024", "Compra", "Alimentacion", "10")
            + "3\n26/02/2024\n0\n"
        )

        self.assertIn("Periodo: 26/02/2024 al 03/03/2024", salida)

        self.comprobar_resumen(
            salida,
            "0.00", "10.00", "-RD$ 10.00",
            0, 1, "Deficit", "REPORTE SEMANAL"
        )

    def test_reporte_semanal_cambio_anio(self):

        salida = ejecutar("3\n28/12/2026\n0\n")

        self.assertIn("Periodo: 28/12/2026 al 03/01/2027", salida)

    def test_reporte_semanal_fecha_invalida(self):

        salida = ejecutar(
            "3\n31/02/2026\n"
            + "9" * 80
            + "\n30/12/9999\n07/12/2026\n0\n"
        )

        self.assertEqual(salida.count("Fecha invalida"), 2)

        self.comprobar_mensajes(salida, [
            "El periodo supera el anio 9999.",
            "Periodo: 07/12/2026 al 13/12/2026"
        ])

    def test_reporte_semanal_cancelacion(self):

        salida = ejecutar("3\n0\n0\n")

        self.comprobar_mensajes(salida, [
            "Reporte cancelado.",
            "Gracias por utilizar el sistema."
        ])

        self.assertNotIn("Periodo:", salida)

    def test_reporte_semanal_recuperado(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("07/12/2026", "Salario", "1000")
                + gasto("13/12/2026", "Compra", "Alimentacion", "0.05")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("3\n07/12/2026\n0\n", temporal)

            self.assertIn("Movimientos recuperados: 2\n", salida)

            self.comprobar_resumen(
                salida,
                "1000.00", "0.05", "RD$ 999.95",
                1, 1, "Superavit", "REPORTE SEMANAL"
            )

            self.assertEqual(leerMovimientos(temporal), antes)

    # PRUEBAS DEL REPORTE MENSUAL

    def test_reporte_mensual_limites(self):

        salida = ejecutar(
            ingreso("30/11/2026", "Ingreso anterior", "999")
            + ingreso("01/12/2026", "Salario", "1000")
            + gasto("31/12/2026", "Compra", "Alimentacion", "250.05")
            + gasto("01/01/2027", "Gasto posterior", "Transporte", "999")
            + "4\n12\n2026\n0\n"
        )

        self.assertIn("Periodo: 01/12/2026 al 31/12/2026", salida)

        self.comprobar_resumen(
            salida,
            "1000.00", "250.05", "RD$ 749.95",
            1, 1, "Superavit", "REPORTE MENSUAL"
        )

    def test_reporte_mensual_duracion(self):

        casos = [
            (2, 2024, 29), (2, 2026, 28),
            (2, 1900, 28), (2, 2000, 29),
            (4, 2026, 30), (12, 2026, 31),
            (12, 9999, 31)
        ]

        for mes, anio, ultimo_dia in casos:
            with self.subTest(mes=mes, anio=anio):

                salida = ejecutar(f"4\n{mes}\n{anio}\n0\n")

                periodo = (
                    f"Periodo: 01/{mes:02d}/{anio:04d} "
                    f"al {ultimo_dia:02d}/{mes:02d}/{anio:04d}"
                )

                self.assertIn(periodo, salida)

    def test_reporte_mensual_vacio(self):

        salida = ejecutar("4\n12\n2026\n0\n")

        self.assertIn("No hay movimientos en este periodo.", salida)

        self.comprobar_resumen(
            salida,
            "0.00", "0.00", "RD$ 0.00",
            0, 0, "Equilibrio", "REPORTE MENSUAL"
        )

    def test_reporte_mensual_datos_invalidos(self):

        entrada = (
            "4\n13\nabc\n-1\n"
            + "9" * 80
            + "\n12\n10000\n2026x\n-1\n2026\n0\n"
        )

        salida = ejecutar(entrada)

        self.assertEqual(salida.count("Mes invalido"), 4)
        self.assertEqual(salida.count("Anio invalido"), 3)

        self.assertIn("Periodo: 01/12/2026 al 31/12/2026", salida)

    def test_reporte_mensual_cancelacion(self):

        for entrada in ["4\n0\n0\n", "4\n12\n0\n0\n"]:
            with self.subTest(entrada=entrada):

                salida = ejecutar(entrada)

                self.comprobar_mensajes(salida, [
                    "Reporte cancelado.",
                    "Gracias por utilizar el sistema."
                ])

                self.assertNotIn("Periodo:", salida)

    def test_reporte_mensual_entrada_incompleta(self):

        for entrada in ["4\n", "4\n12\n"]:
            with self.subTest(entrada=entrada):

                salida = ejecutar(entrada)

                self.assertNotIn("Periodo:", salida)
                self.assertNotIn("Total de ingresos:", salida)

    def test_reporte_mensual_recuperado(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                ingreso("01/12/2026", "Salario", "25000")
                + gasto("15/12/2026", "Compra", "Alimentacion", "1500.50")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("4\n12\n2026\n0\n", temporal)

            self.assertIn("Movimientos recuperados: 2\n", salida)

            self.comprobar_resumen(
                salida,
                "25000.00", "1500.50", "RD$ 23499.50",
                1, 1, "Superavit", "REPORTE MENSUAL"
            )

            self.assertEqual(leerMovimientos(temporal), antes)

    def test_reporte_mensual_separacion_anios(self):

        salida = ejecutar(
            ingreso("01/12/2025", "Salario anterior", "999")
            + ingreso("01/12/2026", "Salario actual", "1000")
            + gasto("15/12/2026", "Compra", "Alimentacion", "200")
            + ingreso("01/12/2027", "Salario posterior", "999")
            + "4\n12\n2026\n0\n"
        )

        self.comprobar_resumen(
            salida,
            "1000.00", "200.00", "RD$ 800.00",
            1, 1, "Superavit", "REPORTE MENSUAL"
        )

    # PRUEBAS DE GASTOS POR CATEGORIA

    def test_categorias_sin_gastos(self):

        entradas = [
            "5\n0\n",
            ingreso("05/12/2026", "Salario", "25000") + "5\n0\n"
        ]

        for entrada in entradas:
            with self.subTest(entrada=entrada):

                salida = ejecutar(entrada)
                categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

                self.assertIn("No hay gastos para analizar.", categorias)
                self.assertNotIn("Categoria de mayor gasto:", categorias)

    def test_categoria_mayor_gasto(self):

        salida = ejecutar(
            ingreso("01/12/2026", "Salario", "25000")
            + gasto("02/12/2026", "Compra", "Alimentacion", "1000.05")
            + gasto("03/12/2026", "Pasaje", "Transporte", "1500")
            + gasto("04/12/2026", "Supermercado", "Alimentacion", "800")
            + "5\n0\n"
        )

        categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

        self.comprobar_mensajes(categorias, [
            "Categoria: alimentacion\n"
            "Total acumulado: RD$ 1800.05\n"
            "Cantidad de gastos: 2\n",

            "Categoria: transporte\n"
            "Total acumulado: RD$ 1500.00\n"
            "Cantidad de gastos: 1\n",

            "Categoria de mayor gasto: alimentacion\n"
            "Gasto acumulado: RD$ 1800.05\n",

            "Total de categorias: 2\n",
            "Total de gastos analizados: RD$ 3300.05\n"
        ])

        self.assertNotIn("Categoria: ingresos\n", categorias)

    def test_categorias_normalizadas(self):

        salida = ejecutar(
            gasto("01/12/2026", "Compra A", "Alimentacion", "100")
            + gasto("02/12/2026", "Compra B", "ALIMENTACION", "200")
            + gasto("03/12/2026", "Compra C", "  alimentacion  ", "300")
            + gasto("04/12/2026", "Factura A", "Servicios Publicos", "10")
            + gasto("05/12/2026", "Factura B", "servicios   publicos", "20")
            + "5\n0\n"
        )

        categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

        self.comprobar_mensajes(categorias, [
            "Total de categorias: 2\n",

            "Categoria: alimentacion\n"
            "Total acumulado: RD$ 600.00\n"
            "Cantidad de gastos: 3\n",

            "Categoria: servicios publicos\n"
            "Total acumulado: RD$ 30.00\n"
            "Cantidad de gastos: 2\n",

            "Categoria de mayor gasto: alimentacion\n",
            "Gasto acumulado: RD$ 600.00\n"
        ])

    def test_categorias_empate(self):

        salida = ejecutar(
            gasto("01/12/2026", "Compra", "Alimentacion", "500")
            + gasto("02/12/2026", "Pasaje", "Transporte", "500")
            + gasto("03/12/2026", "Factura", "Servicios", "100")
            + "5\n0\n"
        )

        categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

        self.assertEqual(
            categorias.count("Categoria de mayor gasto:"), 2
        )

        self.comprobar_mensajes(categorias, [
            "Categoria de mayor gasto: alimentacion\n",
            "Categoria de mayor gasto: transporte\n"
        ])

        self.assertEqual(
            categorias.count("Gasto acumulado: RD$ 500.00\n"), 2
        )

        self.assertNotIn(
            "Categoria de mayor gasto: servicios\n", categorias
        )

    def test_categorias_reporte_semanal(self):

        salida = ejecutar(
            gasto("06/12/2026", "Compra anterior", "Servicios", "9000")
            + gasto("07/12/2026", "Compra", "Alimentacion", "500")
            + gasto("13/12/2026", "Pasaje", "Transporte", "100")
            + gasto("14/12/2026", "Compra posterior", "Educacion", "8000")
            + "3\n07/12/2026\n0\n"
        )

        categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

        self.comprobar_mensajes(categorias, [
            "Total de categorias: 2\n",
            "Total de gastos analizados: RD$ 600.00\n",
            "Categoria de mayor gasto: alimentacion\n",
            "Gasto acumulado: RD$ 500.00\n"
        ])

        self.assertNotIn("Categoria: servicios\n", categorias)
        self.assertNotIn("Categoria: educacion\n", categorias)

    def test_categorias_reporte_mensual(self):

        salida = ejecutar(
            gasto("30/11/2026", "Compra anterior", "Servicios", "9000")
            + gasto("01/12/2026", "Compra", "Alimentacion", "500")
            + gasto("31/12/2026", "Pasaje", "Transporte", "700")
            + gasto("01/01/2027", "Compra posterior", "Educacion", "8000")
            + "4\n12\n2026\n0\n"
        )

        categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

        self.comprobar_mensajes(categorias, [
            "Total de categorias: 2\n",
            "Total de gastos analizados: RD$ 1200.00\n",
            "Categoria de mayor gasto: transporte\n",
            "Gasto acumulado: RD$ 700.00\n"
        ])

        self.assertNotIn("Categoria: servicios\n", categorias)
        self.assertNotIn("Categoria: educacion\n", categorias)

    def test_categorias_recuperadas(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                gasto("01/12/2026", "Compra A", "Transporte", "0.10")
                + gasto("02/12/2026", "Compra B", "TRANSPORTE", "0.20")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("5\n0\n", temporal)

            categorias = salida.split("GASTOS POR CATEGORIA", 1)[1]

            self.comprobar_mensajes(categorias, [
                "Total de categorias: 1\n",
                "Categoria de mayor gasto: transporte\n",
                "Gasto acumulado: RD$ 0.30\n"
            ])

            self.assertEqual(leerMovimientos(temporal), antes)

            self.assertEqual(
                [fila[4] for fila in antes],
                ["Transporte", "TRANSPORTE"]
            )

    # PRUEBAS DEL DIA DE MAYOR GASTO

    def test_dia_mayor_gasto_vacio(self):

        entradas = [
            "5\n0\n",
            ingreso("05/12/2026", "Salario", "25000") + "5\n0\n"
        ]

        for entrada in entradas:
            with self.subTest(entrada=entrada):

                salida = ejecutar(entrada)
                dias = salida.split("GASTOS POR DIA", 1)[1]

                self.assertIn(
                    "No hay gastos para analizar por dia.", dias
                )

                self.assertNotIn("Dia de mayor gasto:", dias)

    def test_dia_mayor_gasto_acumulado(self):

        salida = ejecutar(
            gasto("01/12/2026", "Compra", "Alimentacion", "500.05")
            + gasto("02/12/2026", "Pasaje", "Transporte", "900")
            + ingreso("03/12/2026", "Salario", "25000")
            + gasto("01/12/2026", "Matricula", "Educacion", "750")
            + gasto("03/12/2026", "Factura", "Servicios", "400")
            + "5\n0\n"
        )

        dias = salida.split("GASTOS POR DIA", 1)[1]

        self.comprobar_mensajes(dias, [
            "Dias con gastos: 3\n",
            "Dia de mayor gasto: 01/12/2026\n",
            "Gasto acumulado del dia: RD$ 1250.05\n",
            "Cantidad de gastos del dia: 2\n"
        ])

        self.assertEqual(dias.count("Dia de mayor gasto:"), 1)

    def test_dias_separacion_fechas(self):

        salida = ejecutar(
            gasto("05/12/2025", "Compra A", "Alimentacion", "400")
            + gasto("05/11/2026", "Compra B", "Alimentacion", "600")
            + gasto("05/12/2026", "Compra C", "Alimentacion", "500")
            + "5\n0\n"
        )

        dias = salida.split("GASTOS POR DIA", 1)[1]

        self.comprobar_mensajes(dias, [
            "Dias con gastos: 3\n",
            "Dia de mayor gasto: 05/11/2026\n",
            "Gasto acumulado del dia: RD$ 600.00\n",
            "Cantidad de gastos del dia: 1\n"
        ])

        self.assertEqual(dias.count("Dia de mayor gasto:"), 1)

    def test_dias_empate(self):

        salida = ejecutar(
            gasto("01/12/2026", "Compra", "Alimentacion", "100")
            + gasto("02/12/2026", "Pasaje", "Transporte", "300")
            + gasto("01/12/2026", "Factura", "Servicios", "200")
            + gasto("03/12/2026", "Compra adicional", "Educacion", "50")
            + "5\n0\n"
        )

        dias = salida.split("GASTOS POR DIA", 1)[1]

        self.assertEqual(dias.count("Dia de mayor gasto:"), 2)

        self.comprobar_mensajes(dias, [
            "Dia de mayor gasto: 01/12/2026\n",
            "Dia de mayor gasto: 02/12/2026\n"
        ])

        self.assertEqual(
            dias.count("Gasto acumulado del dia: RD$ 300.00\n"), 2
        )

        self.assertNotIn("Dia de mayor gasto: 03/12/2026\n", dias)

    def test_dias_reporte_semanal(self):

        salida = ejecutar(
            gasto("06/12/2026", "Compra anterior", "Servicios", "9000")
            + gasto("07/12/2026", "Compra", "Alimentacion", "500")
            + gasto("13/12/2026", "Pasaje", "Transporte", "100")
            + gasto("13/12/2026", "Factura", "Servicios", "600")
            + gasto("14/12/2026", "Compra posterior", "Educacion", "8000")
            + "3\n07/12/2026\n0\n"
        )

        dias = salida.split("GASTOS POR DIA", 1)[1]

        self.comprobar_mensajes(dias, [
            "Dias con gastos: 2\n",
            "Dia de mayor gasto: 13/12/2026\n",
            "Gasto acumulado del dia: RD$ 700.00\n",
            "Cantidad de gastos del dia: 2\n"
        ])

        self.assertEqual(dias.count("Dia de mayor gasto:"), 1)
        self.assertNotIn("Dia de mayor gasto: 06/12/2026", dias)
        self.assertNotIn("Dia de mayor gasto: 14/12/2026", dias)

    def test_dias_reporte_mensual(self):

        salida = ejecutar(
            gasto("30/11/2026", "Compra anterior", "Servicios", "9000")
            + gasto("01/12/2026", "Compra", "Alimentacion", "500")
            + gasto("31/12/2026", "Pasaje", "Transporte", "700")
            + gasto("31/12/2026", "Factura", "Servicios", "300.05")
            + gasto("01/01/2027", "Compra posterior", "Educacion", "8000")
            + "4\n12\n2026\n0\n"
        )

        dias = salida.split("GASTOS POR DIA", 1)[1]

        self.comprobar_mensajes(dias, [
            "Dias con gastos: 2\n",
            "Dia de mayor gasto: 31/12/2026\n",
            "Gasto acumulado del dia: RD$ 1000.05\n",
            "Cantidad de gastos del dia: 2\n"
        ])

        self.assertEqual(dias.count("Dia de mayor gasto:"), 1)
        self.assertNotIn("Dia de mayor gasto: 30/11/2026", dias)
        self.assertNotIn("Dia de mayor gasto: 01/01/2027", dias)

    def test_dias_recuperados(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                gasto("05/12/2026", "Compra A", "Alimentacion", "0.10")
                + gasto("05/12/2026", "Compra B", "Transporte", "0.20")
                + gasto("06/12/2026", "Compra C", "Servicios", "0.15")
                + "0\n", temporal
            )

            antes = leerMovimientos(temporal)
            salida = ejecutar("5\n0\n", temporal)

            dias = salida.split("GASTOS POR DIA", 1)[1]

            self.comprobar_mensajes(dias, [
                "Dias con gastos: 2\n",
                "Dia de mayor gasto: 05/12/2026\n",
                "Gasto acumulado del dia: RD$ 0.30\n",
                "Cantidad de gastos del dia: 2\n"
            ])

            self.assertEqual(leerMovimientos(temporal), antes)

    # ==========================================
    # PRUEBAS DE LIMITES MENSUALES
    # ==========================================

    def test_creacion_tabla_limites(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar("0\n", temporal)

            with closing(
                sqlite3.connect(Path(temporal) / "finanzas.db")
            ) as conexion:

                columnas = conexion.execute(
                    "PRAGMA table_info(limites_mensuales)"
                ).fetchall()

                self.assertEqual(
                    [columna[1] for columna in columnas],
                    ["mes", "anio", "limite_centavos"]
                )

                self.assertEqual(columnas[0][5], 1)
                self.assertEqual(columnas[1][5], 2)

            self.assertEqual(leerLimites(temporal), [])

    def test_gastos_dentro_del_limite(self):

        salida = ejecutar(
            limite(12, 2026, "1000")
            + gasto("05/12/2026", "Compra", "Alimentacion", "600.05")
            + "0\n"
        )

        control = salida.rsplit("CONTROL DEL LIMITE MENSUAL", 1)[1]

        self.comprobar_mensajes(control, [
            "Limite mensual: RD$ 1000.00\n",
            "Gastos acumulados: RD$ 600.05\n",
            "Presupuesto disponible: RD$ 399.95\n",
            "Gastos dentro del limite mensual."
        ])

        self.assertNotIn("ALERTA:", salida)

    def test_limite_mensual_alcanzado(self):

        salida = ejecutar(
            limite(12, 2026, "1000")
            + gasto("05/12/2026", "Compra", "Alimentacion", "500.05")
            + gasto("06/12/2026", "Factura", "Servicios", "499.95")
            + "0\n"
        )

        control = salida.rsplit("CONTROL DEL LIMITE MENSUAL", 1)[1]

        self.comprobar_mensajes(control, [
            "Gastos acumulados: RD$ 1000.00\n",
            "Limite mensual alcanzado."
        ])

        self.assertNotIn("ALERTA:", salida)

    def test_limite_mensual_superado(self):

        with tempfile.TemporaryDirectory() as temporal:

            salida = ejecutar(
                limite(12, 2026, "1000")
                + gasto("05/12/2026", "Compra", "Alimentacion", "1000")
                + gasto("06/12/2026", "Extra", "Transporte", "0.01")
                + "0\n", temporal
            )

            control = salida.rsplit("CONTROL DEL LIMITE MENSUAL", 1)[1]

            self.comprobar_mensajes(control, [
                "Gastos acumulados: RD$ 1000.01\n",
                "ALERTA: Limite mensual superado.",
                "Exceso del limite: RD$ 0.01\n"
            ])

            self.assertEqual(len(leerMovimientos(temporal)), 2)

    def test_gasto_sin_limite_configurado(self):

        salida = ejecutar(
            gasto("05/12/2026", "Compra", "Alimentacion", "1000")
            + "0\n"
        )

        self.assertIn("Gasto registrado correctamente.", salida)
        self.assertNotIn("CONTROL DEL LIMITE MENSUAL", salida)
        self.assertNotIn("ALERTA:", salida)

    def test_limites_separacion_periodos(self):

        salida = ejecutar(
            limite(12, 2026, "1000")
            + limite(11, 2026, "5000")
            + limite(12, 2025, "9000")
            + gasto("05/11/2026", "Compra A", "Servicios", "4000")
            + gasto("05/12/2025", "Compra B", "Servicios", "8000")
            + ingreso("01/12/2026", "Salario", "25000")
            + gasto("05/12/2026", "Compra C", "Alimentacion", "300")
            + "0\n"
        )

        control = salida.rsplit("CONTROL DEL LIMITE MENSUAL", 1)[1]

        self.comprobar_mensajes(control, [
            "(12/2026)",
            "Limite mensual: RD$ 1000.00\n",
            "Gastos acumulados: RD$ 300.00\n",
            "Presupuesto disponible: RD$ 700.00\n"
        ])

        self.assertNotIn("ALERTA:", salida)

    def test_limite_persistencia_y_actualizacion(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                limite(12, 2026, "1000.05")
                + limite(1, 2027, "2000")
                + "0\n", temporal
            )

            self.assertEqual(
                leerLimites(temporal),
                [(12, 2026, 100005), (1, 2027, 200000)]
            )

            salida = ejecutar(
                limite(12, 2026, "1500.50") + "0\n",
                temporal
            )

            self.assertIn("Limite actual: RD$ 1000.05\n", salida)
            self.assertIn("Limite mensual guardado correctamente.", salida)

            self.assertEqual(
                leerLimites(temporal),
                [(12, 2026, 150050), (1, 2027, 200000)]
            )

            salida = ejecutar(
                gasto("15/12/2026", "Compra", "Alimentacion", "1600")
                + "0\n", temporal
            )

            self.comprobar_mensajes(salida, [
                "ALERTA: Limite mensual superado.",
                "Exceso del limite: RD$ 99.50\n"
            ])

    def test_limite_datos_invalidos(self):

        with tempfile.TemporaryDirectory() as temporal:

            salida = ejecutar(
                "6\n13\nabc\n12\n10000\n-1\n2026\n"
                "-100\n0.00\n12.345\n"
                + "9" * 80
                + "\n1500,75\n0\n",
                temporal
            )

            self.assertEqual(salida.count("Mes invalido"), 2)
            self.assertEqual(salida.count("Anio invalido"), 2)
            self.assertEqual(salida.count("Limite invalido"), 4)

            self.assertIn(
                "Limite mensual guardado correctamente.", salida
            )

            self.assertEqual(
                leerLimites(temporal),
                [(12, 2026, 150075)]
            )

    def test_limite_cancelacion(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                limite(12, 2026, "1000") + "0\n",
                temporal
            )

            antes = leerLimites(temporal)

            for entrada in [
                "6\n0\n0\n",
                "6\n12\n0\n0\n",
                "6\n12\n2026\n0\n0\n",
                "6\n12\n2026\n"
            ]:
                with self.subTest(entrada=entrada):

                    salida = ejecutar(entrada, temporal)

                    self.assertIn("Configuracion cancelada.", salida)

                    self.assertNotIn(
                        "Limite mensual guardado correctamente.", salida
                    )

                    self.assertEqual(leerLimites(temporal), antes)

    def test_limite_con_gastos_existentes(self):

        salida = ejecutar(
            gasto("01/12/2026", "Compra", "Alimentacion", "1500")
            + limite(12, 2026, "1000")
            + "0\n"
        )

        self.comprobar_mensajes(salida, [
            "Limite mensual guardado correctamente.",
            "Gastos acumulados: RD$ 1500.00\n",
            "ALERTA: Limite mensual superado.",
            "Exceso del limite: RD$ 500.00\n"
        ])

    def test_limite_sin_alerta_por_registro_fallido(self):

        with tempfile.TemporaryDirectory() as temporal:

            ejecutar(
                limite(12, 2026, "1000") + "0\n",
                temporal
            )

            with closing(
                sqlite3.connect(Path(temporal) / "finanzas.db")
            ) as conexion:

                conexion.execute(
                    "CREATE TRIGGER rechazar_gasto "
                    "BEFORE INSERT ON movimientos "
                    "WHEN NEW.tipo = 2 BEGIN "
                    "SELECT RAISE(ABORT, 'Fallo de prueba'); END;"
                )

                conexion.commit()

            salida = ejecutar(
                gasto("05/12/2026", "Compra", "Alimentacion", "2000")
                + "0\n",
                temporal
            )

            self.assertIn("No se pudo guardar el movimiento.", salida)
            self.assertNotIn("CONTROL DEL LIMITE MENSUAL", salida)
            self.assertNotIn("ALERTA:", salida)
            self.assertEqual(leerMovimientos(temporal), [])

            self.assertEqual(
                leerLimites(temporal),
                [(12, 2026, 100000)]
            )


if __name__ == "__main__":

    print("==========================================", flush=True)
    print("     SISTEMA DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("==========================================", flush=True)

    unittest.main(verbosity=2)
