#include <stdio.h>
#include "resumen.h"

// Acumular un movimiento en el resumen financiero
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

// Calcular el resumen de todos los movimientos
ResumenFinanciero calcularResumen(
    const Movimiento movimientos[],
    size_t cantidad)
{
    ResumenFinanciero resumen = {0};

    for (size_t i = 0; i < cantidad; i++)
    {
        acumularMovimiento(&resumen, &movimientos[i]);
    }

    return resumen;
}

// Mostrar un monto con dos decimales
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

// Mostrar los resultados financieros
void mostrarResumen(ResumenFinanciero resumen)
{
    printf("\n==========================================\n");
    printf("          ESTADISTICAS FINANCIERAS\n");
    printf("==========================================\n");

    printf("Total de ingresos: ");
    mostrarMonto(resumen.totalIngresos);
    printf("\n");

    printf("Total de gastos: ");
    mostrarMonto(resumen.totalGastos);
    printf("\n");

    printf("------------------------------------------\n");

    printf("Balance financiero: ");
    mostrarMonto(resumen.balance);
    printf("\n");

    printf("------------------------------------------\n");

    printf("Cantidad de ingresos: %zu\n",
           resumen.cantidadIngresos);

    printf("Cantidad de gastos: %zu\n",
           resumen.cantidadGastos);

    printf("Total de movimientos: %zu\n",
           resumen.cantidadIngresos +
           resumen.cantidadGastos);

    if (resumen.balance > 0)
    {
        printf("Estado financiero: Superavit.\n");
    }
    else if (resumen.balance < 0)
    {
        printf("Estado financiero: Deficit.\n");
    }
    else
    {
        printf("Estado financiero: Equilibrio.\n");
    }

    printf("==========================================\n");
}
