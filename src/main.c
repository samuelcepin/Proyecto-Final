/*************************************************************************************/
/*                    Programación para mecatrónicos                                 */
/*  Nombre:    Samuel Cepin                                                          */
/*  Matricula: 2024-0566                                                             */
/*  Seccion:   Sabados                                                               */
/*  Practica:  Proyecto Final                                                        */
/*  Fecha:     05/12/2026                                                            */
/*  Link Practica: https://github.com/samuelcepin/Proyecto-Final                     */
/*************************************************************************************/


#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <errno.h>
#include "modelo.h"
#include "movimientos.h"
#include "database.h"
#include "resumen.h"
#include "limites.h"

#ifdef CON_LIBCURL
#include "divisas.h"
#endif

void mostrarMenu(void);
void mostrarMovimiento(const Movimiento *movimiento);
void mostrarHistorial(const Movimiento movimientos[], size_t cantidad);
void buscarMovimiento(const Movimiento movimientos[], size_t cantidad);
void mostrarHistorialOrdenado(const Movimiento movimientos[], size_t cantidad);

int main(void)
{
    int opcion = -1;
    int caracter;
    char entrada[32];
    char extra;

    Movimiento movimientos[MAX_MOVIMIENTOS];
    size_t cantidad = 0;

    sqlite3 *db = NULL;

    if (!abrirBaseDatos("finanzas.db", &db))
        return 1;

    if (!inicializarBaseDatos(db) ||
        !inicializarLimites(db))
    {
        cerrarBaseDatos(db);
        return 1;
    }

    printf("\nBase de datos inicializada correctamente.\n");

    if (!cargarMovimientos(
            db,
            movimientos,
            &cantidad,
            MAX_MOVIMIENTOS))
    {
        cerrarBaseDatos(db);
        return 1;
    }

    printf("Movimientos recuperados: %zu\n", cantidad);

    do
    {
        mostrarMenu();

        printf("Seleccione una opcion: ");

        if (fgets(entrada, sizeof(entrada), stdin) == NULL)
            break;

        if (strchr(entrada, '\n') == NULL)
        {
            while ((caracter = getchar()) != '\n' &&
                   caracter != EOF)
            {
            }

            printf("\nEntrada invalida.\n");

            opcion = -1;
            continue;
        }

#ifdef CON_LIBCURL

        // Comprobar la opcion de consulta de divisas
        char letra;

        if (sscanf(entrada, " %c %c", &letra, &extra) == 1 &&
            (letra == 'D' || letra == 'd'))
        {
            mostrarTasaCambio(db);

            opcion = -1;
            continue;
        }

#endif

        if (sscanf(entrada, " %1d %c", &opcion, &extra) != 1)
        {
            printf("\nEntrada invalida.\n");

            opcion = -1;
            continue;
        }

        switch (opcion)
        {
            case 1:
                if (!registrarIngreso(
                        db,
                        movimientos,
                        &cantidad,
                        MAX_MOVIMIENTOS))
                {
                    printf("\nRegistro cancelado por fin de entrada.\n");
                    opcion = 0;
                }

                break;

            case 2:
            {
                size_t cantidadAnterior = cantidad;

                if (!registrarGasto(
                        db,
                        movimientos,
                        &cantidad,
                        MAX_MOVIMIENTOS))
                {
                    printf("\nRegistro cancelado por fin de entrada.\n");
                    opcion = 0;
                }
                else if (cantidad > cantidadAnterior)
                {
                    comprobarLimiteMensual(
                        db,
                        movimientos,
                        cantidad,
                        movimientos[cantidad - 1].fecha
                    );
                }

                break;
            }

            case 3:
                mostrarReporteSemanal(movimientos, cantidad);
                break;

            case 4:
                mostrarReporteMensual(movimientos, cantidad);
                break;

            case 5:
                mostrarResumen(
                    calcularResumen(movimientos, cantidad)
                );

                mostrarCategorias(movimientos, cantidad);

                mostrarDiaMayorGasto(
                    movimientos,
                    cantidad,
                    NULL,
                    NULL
                );

                break;

            case 6:
                configurarLimiteMensual(
                    db,
                    movimientos,
                    cantidad
                );

                break;

            case 7:
                mostrarHistorial(movimientos, cantidad);
                break;

            case 8:
                buscarMovimiento(movimientos, cantidad);
                break;

            case 9:
                mostrarHistorialOrdenado(movimientos, cantidad);
                break;

            case 0:
                printf("\nGracias por utilizar el sistema.\n");
                break;

            default:
                printf("\nOpcion invalida. Intente nuevamente.\n");
        }

    } while (opcion != 0);

    cerrarBaseDatos(db);

    return 0;
}

// Mostrar el menu principal
void mostrarMenu(void)
{
    printf("\n==========================================\n");
    printf("   SISTEMA DE GESTION FINANCIERA PERSONAL\n");
    printf("==========================================\n");
    printf("1. Registrar ingresos\n");
    printf("2. Registrar gastos\n");
    printf("3. Reporte semanal\n");
    printf("4. Reporte mensual\n");
    printf("5. Estadisticas financieras\n");
    printf("6. Configurar limite mensual\n");
    printf("7. Consultar historial financiero\n");
    printf("8. Buscar movimiento por ID\n");
    printf("9. Ordenar movimientos por fecha\n");

#ifdef CON_LIBCURL
    printf("D. Consultar tasa de cambio USD/DOP\n");
#endif

    printf("0. Salir\n");
    printf("==========================================\n");
}

// Mostrar un movimiento
void mostrarMovimiento(const Movimiento *movimiento)
{
    printf("ID: %lld\n", movimiento->id);

    printf("Tipo: %s\n",
           movimiento->tipo == INGRESO ? "Ingreso" : "Gasto");

    printf("Fecha: %02d/%02d/%04d\n",
           movimiento->fecha.dia,
           movimiento->fecha.mes,
           movimiento->fecha.anio);

    printf("Descripcion: %s\n", movimiento->descripcion);
    printf("Categoria: %s\n", movimiento->categoria);

    printf("Monto: RD$ %lld.%02lld\n",
           movimiento->montoCentavos / 100,
           movimiento->montoCentavos % 100);

    printf("------------------------------------------\n");
}

// Mostrar el historial original
void mostrarHistorial(
    const Movimiento movimientos[],
    size_t cantidad)
{
    printf("\n==========================================\n");
    printf("          HISTORIAL FINANCIERO\n");
    printf("==========================================\n");

    if (cantidad == 0)
    {
        printf("No hay movimientos registrados.\n");
        return;
    }

    for (size_t i = 0; i < cantidad; i++)
        mostrarMovimiento(&movimientos[i]);

    printf("Total de movimientos: %zu\n", cantidad);
}

// Busqueda secuencial por identificador
void buscarMovimiento(
    const Movimiento movimientos[],
    size_t cantidad)
{
    char entrada[64];
    char *salto;
    char *fin;
    int caracter;
    long long id;

    printf("\nBUSQUEDA DE MOVIMIENTOS\n");

    if (cantidad == 0)
    {
        printf("No hay movimientos registrados.\n");
        return;
    }

    printf("Introduzca el ID: ");

    if (fgets(entrada, sizeof(entrada), stdin) == NULL)
        return;

    salto = strchr(entrada, '\n');

    if (salto == NULL)
    {
        while ((caracter = getchar()) != '\n' &&
               caracter != EOF)
        {
        }

        printf("ID invalido.\n");
        return;
    }

    *salto = '\0';

    if (salto > entrada && salto[-1] == '\r')
        salto[-1] = '\0';

    if (entrada[0] == '\0' ||
        strspn(entrada, "0123456789") != strlen(entrada))
    {
        printf("ID invalido.\n");
        return;
    }

    errno = 0;

    id = strtoll(entrada, &fin, 10);

    if (errno == ERANGE || *fin != '\0' || id <= 0)
    {
        printf("ID invalido.\n");
        return;
    }

    for (size_t i = 0; i < cantidad; i++)
    {
        if (movimientos[i].id == id)
        {
            printf("\nMOVIMIENTO ENCONTRADO\n");

            mostrarMovimiento(&movimientos[i]);

            return;
        }
    }

    printf("No se encontro el movimiento con ID %lld.\n", id);
}

// Comparar fechas
static int compararFechas(Fecha a, Fecha b)
{
    if (a.anio != b.anio)
        return a.anio - b.anio;

    if (a.mes != b.mes)
        return a.mes - b.mes;

    return a.dia - b.dia;
}

// Ordenamiento por insercion
void mostrarHistorialOrdenado(
    const Movimiento movimientos[],
    size_t cantidad)
{
    size_t indices[MAX_MOVIMIENTOS];

    printf("\nHISTORIAL ORDENADO POR FECHA\n");

    if (cantidad == 0)
    {
        printf("No hay movimientos registrados.\n");
        return;
    }

    for (size_t i = 0; i < cantidad; i++)
        indices[i] = i;

    for (size_t i = 1; i < cantidad; i++)
    {
        size_t actual = indices[i];
        size_t j = i;

        while (j > 0 &&
               compararFechas(
                   movimientos[indices[j - 1]].fecha,
                   movimientos[actual].fecha) > 0)
        {
            indices[j] = indices[j - 1];
            j--;
        }

        indices[j] = actual;
    }

    for (size_t i = 0; i < cantidad; i++)
        mostrarMovimiento(&movimientos[indices[i]]);

    printf("Total de movimientos: %zu\n", cantidad);
}