import sys
import subprocess
import unittest
import sqlite3
import tempfile
from pathlib import Path
from datetime import date, timedelta
from contextlib import closing

import ejecutar_pruebas as base

INSERTAR_MOVIMIENTO = (
    "INSERT INTO movimientos "
    "(tipo, fecha, descripcion, categoria, monto_centavos) "
    "VALUES (?, ?, ?, ?, ?)"
)

def ejecutar_error(directorio):

    return subprocess.run(
        [str(base.PROGRAMA)],
        input="0\n",
        capture_output=True,
        text=True,
        cwd=directorio,
        timeout=10
    )

class PruebasFinales(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        base.PruebasFinancieras.setUpClass()

    def comprobar_integridad(self, directorio):

        with closing(sqlite3.connect(
            Path(directorio) / "finanzas.db"
        )) as conexion:

            self.assertEqual(
                conexion.execute(
                    "PRAGMA integrity_check"
                ).fetchall(),
                [("ok",)]
            )

    # Comprobar la capacidad maxima de categorias y fechas
    def test_capacidad_categorias_y_fechas(self):

        with tempfile.TemporaryDirectory() as temporal:

            base.ejecutar("0\n", temporal)

            inicio = date(2024, 1, 1)

            filas = [
                (
                    2,
                    (inicio + timedelta(days=i)).isoformat(),
                    "Gasto de prueba",
                    f"Categoria {i:04d}",
                    i + 1
                )
                for i in range(1000)
            ]

            with closing(sqlite3.connect(
                Path(temporal) / "finanzas.db"
            )) as conexion:

                conexion.executemany(
                    INSERTAR_MOVIMIENTO,
                    filas
                )

                conexion.commit()

            antes = base.leerMovimientos(temporal)

            salida = base.ejecutar("5\n0\n", temporal)

            ultimo = inicio + timedelta(days=999)

            mensajes = [
                "Movimientos recuperados: 1000\n",
                "Total de gastos: RD$ 5005.00\n",
                "Total de categorias: 1000\n",
                "Categoria de mayor gasto: categoria 0999\n",
                "Gasto acumulado: RD$ 10.00\n",
                "Dias con gastos: 1000\n",
                f"Dia de mayor gasto: {ultimo:%d/%m/%Y}\n",
                "Gasto acumulado del dia: RD$ 10.00\n"
            ]

            for mensaje in mensajes:
                self.assertIn(mensaje, salida)

            self.assertEqual(
                base.leerMovimientos(temporal),
                antes
            )

            self.comprobar_integridad(temporal)

    # Comprobar que no se exceda la capacidad del arreglo
    def test_base_supera_capacidad(self):

        with tempfile.TemporaryDirectory() as temporal:

            base.ejecutar("0\n", temporal)

            with closing(sqlite3.connect(
                Path(temporal) / "finanzas.db"
            )) as conexion:

                conexion.executemany(
                    INSERTAR_MOVIMIENTO,
                    [
                        (1, "2026-12-05", "Prueba", "Ingresos", 100)
                    ] * 1001
                )

                conexion.commit()

            antes = base.leerMovimientos(temporal)

            resultado = ejecutar_error(temporal)

            self.assertNotEqual(
                resultado.returncode,
                0
            )

            self.assertIn(
                "La base supera la capacidad",
                resultado.stderr
            )

            self.assertEqual(len(antes), 1001)

            self.assertEqual(
                base.leerMovimientos(temporal),
                antes
            )

    # Detectar registros almacenados incorrectamente
    def test_registros_invalidos_almacenados(self):

        filas = [
            (2, "2026-02-30", "Compra", "Servicios", 100),
            (2, "2026-12-05", "x" * 100, "Servicios", 100),
            (2, "2026-12-05", "A\x00B", "Servicios", 100),
            (2, "2026-12-05", "Compra", "Servicios", 12.5)
        ]

        for fila in filas:

            with self.subTest(fila=fila):

                with tempfile.TemporaryDirectory() as temporal:

                    base.ejecutar("0\n", temporal)

                    with closing(sqlite3.connect(
                        Path(temporal) / "finanzas.db"
                    )) as conexion:

                        conexion.execute(
                            INSERTAR_MOVIMIENTO,
                            fila
                        )

                        conexion.commit()

                    antes = base.leerMovimientos(temporal)

                    resultado = ejecutar_error(temporal)

                    self.assertNotEqual(
                        resultado.returncode,
                        0
                    )

                    self.assertIn(
                        "Movimiento almacenado invalido.",
                        resultado.stderr
                    )

                    self.assertEqual(
                        base.leerMovimientos(temporal),
                        antes
                    )

    # Verificar las restricciones de las tablas
    def test_restricciones_sqlite(self):

        with tempfile.TemporaryDirectory() as temporal:

            base.ejecutar(
                base.limite(12, 2026, "1000") + "0\n",
                temporal
            )

            with closing(sqlite3.connect(
                Path(temporal) / "finanzas.db"
            )) as conexion:

                filas = [
                    (3, "2026-12-05", "Compra", "Servicios", 100),
                    (2, "2026-12-05", "Compra", "Servicios", 0),
                    (2, "2026-12-05", "Compra", "Servicios", 100000000001),
                    (2, None, "Compra", "Servicios", 100)
                ]

                for fila in filas:

                    with self.subTest(fila=fila):

                        with self.assertRaises(sqlite3.IntegrityError):

                            conexion.execute(
                                INSERTAR_MOVIMIENTO,
                                fila
                            )

                        conexion.rollback()

                limitesInvalidos = [
                    (13, 2026, 100),
                    (12, 0, 100),
                    (11, 2026, 0),
                    (11, 2026, 100000000001),
                    (12, 2026, 200)
                ]

                for fila in limitesInvalidos:

                    with self.subTest(limite=fila):

                        with self.assertRaises(sqlite3.IntegrityError):

                            conexion.execute(
                                "INSERT INTO limites_mensuales "
                                "(mes, anio, limite_centavos) "
                                "VALUES (?, ?, ?)",
                                fila
                            )

                        conexion.rollback()

            self.assertEqual(
                base.leerMovimientos(temporal),
                []
            )

            self.assertEqual(
                base.leerLimites(temporal),
                [(12, 2026, 100000)]
            )

            self.comprobar_integridad(temporal)

    # Verificar calculos con cantidades grandes
    def test_montos_maximos(self):

        salida = base.ejecutar(
            base.limite(12, 2026, "1000000000")
            + base.ingreso(
                "01/12/2026",
                "Ingreso",
                "0.01"
            )
            + base.gasto(
                "05/12/2026",
                "Compra A",
                "Servicios",
                "1000000000"
            )
            + base.gasto(
                "05/12/2026",
                "Compra B",
                "Servicios",
                "1000000000"
            )
            + "5\n0\n"
        )

        mensajes = [
            "Limite mensual alcanzado.",
            "ALERTA: Limite mensual superado.",
            "Exceso del limite: RD$ 1000000000.00\n",
            "Total de gastos: RD$ 2000000000.00\n",
            "Balance financiero: -RD$ 1999999999.99\n",
            "Gasto acumulado del dia: RD$ 2000000000.00\n"
        ]

        for mensaje in mensajes:
            self.assertIn(mensaje, salida)

    # Verificar las fechas minima y maxima admitidas
    def test_fechas_extremas(self):

        with tempfile.TemporaryDirectory() as temporal:

            base.ejecutar(
                base.ingreso(
                    "01/01/0001",
                    "Ingreso inicial",
                    "100"
                )
                + base.gasto(
                    "31/12/9999",
                    "Compra final",
                    "Servicios",
                    "50"
                )
                + "0\n",
                temporal
            )

            self.assertEqual(
                [
                    fila[2]
                    for fila in base.leerMovimientos(temporal)
                ],
                ["0001-01-01", "9999-12-31"]
            )

            salida = base.ejecutar(
                "4\n1\n1\n0\n",
                temporal
            )

            self.assertIn(
                "Periodo: 01/01/0001 al 31/01/0001",
                salida
            )

            self.assertIn(
                "Total de ingresos: RD$ 100.00\n",
                salida
            )

            self.assertIn(
                "Total de gastos: RD$ 0.00\n",
                salida
            )

            salida = base.ejecutar(
                "3\n25/12/9999\n0\n",
                temporal
            )

            self.assertIn(
                "Periodo: 25/12/9999 al 31/12/9999",
                salida
            )

            self.assertIn(
                "Dia de mayor gasto: 31/12/9999\n",
                salida
            )

            self.assertIn(
                "Total de gastos: RD$ 50.00\n",
                salida
            )

    # Simular un error al actualizar el presupuesto
    def test_error_actualizacion_limite(self):

        with tempfile.TemporaryDirectory() as temporal:

            base.ejecutar(
                base.limite(12, 2026, "1000") + "0\n",
                temporal
            )

            with closing(sqlite3.connect(
                Path(temporal) / "finanzas.db"
            )) as conexion:

                conexion.execute(
                    "CREATE TRIGGER rechazar_limite "
                    "BEFORE INSERT ON limites_mensuales "
                    "BEGIN "
                    "SELECT RAISE(ABORT, 'Fallo de prueba'); "
                    "END;"
                )

                conexion.commit()

            salida = base.ejecutar(
                base.limite(12, 2026, "2000") + "0\n",
                temporal
            )

            self.assertIn(
                "No se pudo guardar el limite mensual.",
                salida
            )

            self.assertNotIn(
                "Limite mensual guardado correctamente.",
                salida
            )

            self.assertNotIn(
                "CONTROL DEL LIMITE MENSUAL",
                salida
            )

            self.assertEqual(
                base.leerLimites(temporal),
                [(12, 2026, 100000)]
            )

            self.comprobar_integridad(temporal)

    # Comprobar el comportamiento ante una base danada
    def test_archivo_base_danado(self):

        with tempfile.TemporaryDirectory() as temporal:

            ruta = Path(temporal) / "finanzas.db"

            contenido = (
                b"Archivo que no contiene una base SQLite\n"
                * 100
            )

            ruta.write_bytes(contenido)

            resultado = ejecutar_error(temporal)

            self.assertNotEqual(
                resultado.returncode,
                0
            )

            self.assertNotIn(
                "SISTEMA DE GESTION FINANCIERA PERSONAL",
                resultado.stdout
            )

            self.assertEqual(
                ruta.read_bytes(),
                contenido
            )

    # Verificar compatibilidad con bases anteriores
    def test_compatibilidad_base_anterior(self):

        with tempfile.TemporaryDirectory() as temporal:

            base.ejecutar(
                base.ingreso(
                    "01/12/2026",
                    "Salario",
                    "1000"
                )
                + "0\n",
                temporal
            )

            antes = base.leerMovimientos(temporal)

            with closing(sqlite3.connect(
                Path(temporal) / "finanzas.db"
            )) as conexion:

                conexion.execute(
                    "DROP TABLE limites_mensuales"
                )

                conexion.commit()

            salida = base.ejecutar(
                base.limite(12, 2026, "500") + "0\n",
                temporal
            )

            self.assertIn(
                "Movimientos recuperados: 1\n",
                salida
            )

            self.assertEqual(
                base.leerMovimientos(temporal),
                antes
            )

            self.assertEqual(
                base.leerLimites(temporal),
                [(12, 2026, 50000)]
            )

            self.comprobar_integridad(temporal)

    # Comprobar el funcionamiento conjunto del sistema
    def test_flujo_integral(self):

        with tempfile.TemporaryDirectory() as temporal:

            salida = base.ejecutar(
                base.limite(12, 2026, "1000")
                + base.ingreso(
                    "07/12/2026",
                    "Salario",
                    "2500"
                )
                + base.gasto(
                    "13/12/2026",
                    "Compra",
                    "Alimentacion",
                    "700"
                )
                + base.gasto(
                    "07/12/2026",
                    "Pasaje",
                    "Transporte",
                    "400.05"
                )
                + "0\n",
                temporal
            )

            self.assertIn(
                "Exceso del limite: RD$ 100.05\n",
                salida
            )

            antes = base.leerMovimientos(temporal)

            limites = base.leerLimites(temporal)

            self.assertEqual(len(antes), 3)

            # Comprobar los tres reportes financieros
            entradas = [
                "3\n07/12/2026\n0\n",
                "4\n12\n2026\n0\n",
                "5\n0\n"
            ]

            for entrada in entradas:

                with self.subTest(entrada=entrada):

                    salida = base.ejecutar(
                        entrada,
                        temporal
                    )

                    self.assertIn(
                        "Balance financiero: RD$ 1399.95\n",
                        salida
                    )

                    self.assertIn(
                        "Categoria de mayor gasto: alimentacion\n",
                        salida
                    )

                    self.assertIn(
                        "Dia de mayor gasto: 13/12/2026\n",
                        salida
                    )

            # Comprobar el ordenamiento cronologico
            salida = base.ejecutar(
                "9\n0\n",
                temporal
            )

            ordenado = salida.split(
                "HISTORIAL ORDENADO POR FECHA",
                1
            )[1]

            ids = [
                linea
                for linea in ordenado.splitlines()
                if linea.startswith("ID: ")
            ]

            self.assertEqual(
                ids,
                ["ID: 1", "ID: 3", "ID: 2"]
            )

            # Comprobar la busqueda por ID
            salida = base.ejecutar(
                "8\n2\n0\n",
                temporal
            )

            self.assertIn(
                "MOVIMIENTO ENCONTRADO",
                salida
            )

            self.assertIn(
                "Descripcion: Compra\n",
                salida
            )

            # Comprobar que las consultas no alteren la base
            self.assertEqual(
                base.leerMovimientos(temporal),
                antes
            )

            self.assertEqual(
                base.leerLimites(temporal),
                limites
            )

            self.comprobar_integridad(temporal)

if __name__ == "__main__":

    cargador = unittest.TestLoader()

    suite = unittest.TestSuite()

    # Incorporar las pruebas financieras anteriores
    suite.addTests(
        cargador.loadTestsFromTestCase(
            base.PruebasFinancieras
        )
    )

    # Incorporar las pruebas finales
    suite.addTests(
        cargador.loadTestsFromTestCase(
            PruebasFinales
        )
    )

    # Incorporar las pruebas opcionales de libcurl
    if "--sin-divisas" not in sys.argv[1:]:

        import ejecutar_pruebas_divisas as divisas

        suite.addTests(
            cargador.loadTestsFromTestCase(
                divisas.PruebasDivisas
            )
        )

    print(
        f"Total de pruebas seleccionadas: {suite.countTestCases()}",
        flush=True
    )

    resultado = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    sys.exit(
        0 if resultado.wasSuccessful() else 1
    )