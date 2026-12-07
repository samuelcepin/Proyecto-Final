#include <stdio.h>
#include <string.h>
#include "resumen.h"
#include "validaciones.h"

// Acumular un movimiento
void acumularMovimiento(ResumenFinanciero *resumen,
                        const Movimiento *movimiento)
{
    if (movimiento->tipo == INGRESO)
    {
        resumen->totalIngresos += movimiento->montoCentavos;
        resumen->cantidadIngresos++;
    }
    else if (movimiento->tipo == GASTO)
    {
        resumen->totalGastos += movimiento->montoCentavos;
        resumen->cantidadGastos++;
    }

    resumen->balance =
        resumen->totalIngresos - resumen->totalGastos;
}

// Calcular el resumen general
ResumenFinanciero calcularResumen(
    const Movimiento movimientos[],
    size_t cantidad)
{
    ResumenFinanciero resumen = {0};

    for (size_t i = 0; i < cantidad; i++)
        acumularMovimiento(&resumen, &movimientos[i]);

    return resumen;
}

// Convertir una fecha en un numero comparable
static long claveFecha(Fecha fecha)
{
    return fecha.anio * 10000L +
           fecha.mes * 100L +
           fecha.dia;
}

// Calcular el resumen de un periodo determinado
ResumenFinanciero calcularResumenPeriodo(
    const Movimiento movimientos[],
    size_t cantidad,
    Fecha inicio,
    Fecha fin)
{
    ResumenFinanciero resumen = {0};

    long desde = claveFecha(inicio);
    long hasta = claveFecha(fin);

    for (size_t i = 0; i < cantidad; i++)
    {
        long actual = claveFecha(movimientos[i].fecha);

        if (actual >= desde && actual <= hasta)
        {
            acumularMovimiento(&resumen, &movimientos[i]);
        }
    }

    return resumen;
}

// Avanzar una fecha al dia siguiente
static int avanzarDia(Fecha *fecha)
{
    if (fecha->anio == 9999 &&
        fecha->mes == 12 &&
        fecha->dia == 31)
    {
        return 0;
    }

    fecha->dia++;

    if (fecha->dia > diasDelMes(fecha->mes, fecha->anio))
    {
        fecha->dia = 1;
        fecha->mes++;

        if (fecha->mes > 12)
        {
            fecha->mes = 1;
            fecha->anio++;
        }
    }

    return 1;
}

// Calcular el ultimo dia del periodo semanal
static int calcularFinSemana(Fecha inicio, Fecha *fin)
{
    *fin = inicio;

    for (int i = 0; i < 6; i++)
    {
        if (!avanzarDia(fin))
            return 0;
    }

    return 1;
}

// Mostrar montos positivos y negativos
static void mostrarMonto(long long centavos)
{
    if (centavos < 0)
    {
        printf("-");
        centavos = -centavos;
    }

    printf("RD$ %lld.%02lld",
           centavos / 100,
           centavos % 100);
}

// Mostrar los resultados de cualquier resumen
static void mostrarTotales(ResumenFinanciero resumen)
{
    printf("Total de ingresos: ");
    mostrarMonto(resumen.totalIngresos);

    printf("\nTotal de gastos: ");
    mostrarMonto(resumen.totalGastos);

    printf("\n------------------------------------------\n");

    printf("Balance financiero: ");
    mostrarMonto(resumen.balance);

    printf("\n------------------------------------------\n");

    printf("Cantidad de ingresos: %zu\n",
           resumen.cantidadIngresos);

    printf("Cantidad de gastos: %zu\n",
           resumen.cantidadGastos);

    printf("Total de movimientos: %zu\n",
           resumen.cantidadIngresos +
           resumen.cantidadGastos);

    if (resumen.balance > 0)
        printf("Estado financiero: Superavit.\n");

    else if (resumen.balance < 0)
        printf("Estado financiero: Deficit.\n");

    else
        printf("Estado financiero: Equilibrio.\n");

    printf("==========================================\n");
}

// Mostrar las estadisticas generales
void mostrarResumen(ResumenFinanciero resumen)
{
    printf("\n==========================================\n");
    printf("          ESTADISTICAS FINANCIERAS\n");
    printf("==========================================\n");

    mostrarTotales(resumen);
}

// Generar el reporte semanal
void mostrarReporteSemanal(
    const Movimiento movimientos[],
    size_t cantidad)
{
    char entrada[64];
    Fecha inicio, fin;

    printf("\n==========================================\n");
    printf("             REPORTE SEMANAL\n");
    printf("==========================================\n");

    while (1)
    {
        printf("Fecha inicial (DD/MM/AAAA) o 0 para cancelar: ");

        if (fgets(entrada, sizeof(entrada), stdin) == NULL)
            return;

        char *salto = strchr(entrada, '\n');

        if (salto == NULL)
        {
            int caracter;

            while ((caracter = getchar()) != '\n' &&
                   caracter != EOF)
            {
            }

            printf("Fecha invalida. Intente nuevamente.\n");
            continue;
        }

        *salto = '\0';

        if (salto > entrada && salto[-1] == '\r')
            salto[-1] = '\0';

        // Permitir cancelar el reporte
        if (strcmp(entrada, "0") == 0)
        {
            printf("Reporte cancelado.\n");
            return;
        }

        if (!convertirFecha(entrada, &inicio))
        {
            printf("Fecha invalida. Intente nuevamente.\n");
            continue;
        }

        if (!calcularFinSemana(inicio, &fin))
        {
            printf("El periodo supera el anio 9999.\n");
            continue;
        }

        break;
    }

    printf("\nPeriodo: %02d/%02d/%04d al %02d/%02d/%04d\n",
           inicio.dia,
           inicio.mes,
           inicio.anio,
           fin.dia,
           fin.mes,
           fin.anio);

    ResumenFinanciero resumen =
        calcularResumenPeriodo(movimientos,
                               cantidad,
                               inicio,
                               fin);

    if (resumen.cantidadIngresos +
        resumen.cantidadGastos == 0)
    {
        printf("No hay movimientos en este periodo.\n");
    }

    mostrarTotales(resumen);
}
