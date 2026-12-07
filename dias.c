#include <stdio.h>
#include "resumen.h"
#include "movimientos.h"

// Estructura para acumular gastos por fecha
typedef struct
{
    Fecha fecha;
    long long totalCentavos;
    size_t cantidadGastos;

} GastoDiario;

// Convertir una fecha en un numero comparable
static long claveDia(Fecha fecha)
{
    return fecha.anio * 10000L +
           fecha.mes * 100L +
           fecha.dia;
}

// Determinar el dia de mayor gasto
void mostrarDiaMayorGasto(
    const Movimiento movimientos[],
    size_t cantidad,
    const Fecha *inicio,
    const Fecha *fin)
{
    GastoDiario dias[MAX_MOVIMIENTOS];

    size_t cantidadDias = 0;
    long long mayorGasto = 0;

    printf("\n==========================================\n");
    printf("             GASTOS POR DIA\n");
    printf("==========================================\n");

    for (size_t i = 0; i < cantidad; i++)
    {
        // Ignorar los ingresos
        if (movimientos[i].tipo != GASTO)
            continue;

        long actual = claveDia(movimientos[i].fecha);

        // Filtrar por el periodo seleccionado
        if ((inicio != NULL && actual < claveDia(*inicio)) ||
            (fin != NULL && actual > claveDia(*fin)))
        {
            continue;
        }

        size_t j;

        // Buscar si la fecha ya esta registrada
        for (j = 0; j < cantidadDias; j++)
        {
            if (claveDia(dias[j].fecha) == actual)
                break;
        }

        // Crear un nuevo registro diario
        if (j == cantidadDias)
        {
            if (cantidadDias >= MAX_MOVIMIENTOS)
            {
                printf("Capacidad de dias alcanzada.\n");
                return;
            }

            dias[j].fecha = movimientos[i].fecha;

            dias[j].totalCentavos = 0;
            dias[j].cantidadGastos = 0;

            cantidadDias++;
        }

        // Acumular los gastos del dia
        dias[j].totalCentavos += movimientos[i].montoCentavos;

        dias[j].cantidadGastos++;

        // Actualizar el mayor gasto
        if (dias[j].totalCentavos > mayorGasto)
            mayorGasto = dias[j].totalCentavos;
    }

    // Comprobar si existen gastos
    if (cantidadDias == 0)
    {
        printf("No hay gastos para analizar por dia.\n");
        return;
    }

    printf("Dias con gastos: %zu\n", cantidadDias);

    // Mostrar todos los dias empatados en el mayor gasto
    for (size_t i = 0; i < cantidadDias; i++)
    {
        if (dias[i].totalCentavos == mayorGasto)
        {
            printf("Dia de mayor gasto: %02d/%02d/%04d\n",
                   dias[i].fecha.dia,
                   dias[i].fecha.mes,
                   dias[i].fecha.anio);

            printf("Gasto acumulado del dia: RD$ %lld.%02lld\n",
                   mayorGasto / 100,
                   mayorGasto % 100);

            printf("Cantidad de gastos del dia: %zu\n",
                   dias[i].cantidadGastos);

            printf("------------------------------------------\n");
        }
    }
}
