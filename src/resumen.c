#include <stdio.h>
#include <string.h>
#include "resumen.h"
#include "validaciones.h"
#include "movimientos.h"
#include "utilidades.h"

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

// Calcular el resumen de un periodo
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
            acumularMovimiento(&resumen, &movimientos[i]);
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

// Calcular el final del periodo semanal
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

// Normalizar el nombre de una categoria
static void normalizarCategoria(const char *origen,
                                char destino[])
{
    size_t j = 0;
    int espacioPendiente = 0;

    for (size_t i = 0; origen[i] != '\0'; i++)
    {
        char caracter = origen[i];

        if (caracter == ' ')
        {
            if (j > 0)
                espacioPendiente = 1;

            continue;
        }

        if (espacioPendiente)
        {
            destino[j++] = ' ';
            espacioPendiente = 0;
        }

        if (caracter >= 'A' && caracter <= 'Z')
            caracter = caracter - 'A' + 'a';

        destino[j++] = caracter;
    }

    destino[j] = '\0';
}

// Agrupar los gastos por categoria
static void mostrarCategoriasPeriodo(
    const Movimiento movimientos[],
    size_t cantidad,
    const Fecha *inicio,
    const Fecha *fin)
{
    CategoriaGasto categorias[MAX_MOVIMIENTOS];

    size_t cantidadCategorias = 0;

    long long mayorGasto = 0;
    long long totalGastos = 0;

    printf("\n==========================================\n");
    printf("          GASTOS POR CATEGORIA\n");
    printf("==========================================\n");

    for (size_t i = 0; i < cantidad; i++)
    {
        if (movimientos[i].tipo != GASTO)
            continue;

        long actual = claveFecha(movimientos[i].fecha);

        if ((inicio != NULL && actual < claveFecha(*inicio)) ||
            (fin != NULL && actual > claveFecha(*fin)))
        {
            continue;
        }

        char nombre[MAX_CATEGORIA];

        normalizarCategoria(
            movimientos[i].categoria,
            nombre
        );

        size_t j;

        // Buscar la categoria
        for (j = 0; j < cantidadCategorias; j++)
        {
            if (strcmp(categorias[j].nombre, nombre) == 0)
                break;
        }

        // Crear una nueva categoria
        if (j == cantidadCategorias)
        {
            if (cantidadCategorias >= MAX_MOVIMIENTOS)
            {
                printf("Capacidad de categorias alcanzada.\n");
                return;
            }

            strcpy(categorias[j].nombre, nombre);

            categorias[j].totalCentavos = 0;
            categorias[j].cantidadGastos = 0;

            cantidadCategorias++;
        }

        categorias[j].totalCentavos +=
            movimientos[i].montoCentavos;

        categorias[j].cantidadGastos++;

        totalGastos += movimientos[i].montoCentavos;
    }

    if (cantidadCategorias == 0)
    {
        printf("No hay gastos para analizar.\n");
        return;
    }

    // Mostrar las categorias acumuladas
    for (size_t i = 0; i < cantidadCategorias; i++)
    {
        printf("Categoria: %s\n", categorias[i].nombre);

        printf("Total acumulado: ");
        mostrarMonto(categorias[i].totalCentavos);
        printf("\n");

        printf("Cantidad de gastos: %zu\n",
               categorias[i].cantidadGastos);

        printf("------------------------------------------\n");

        if (categorias[i].totalCentavos > mayorGasto)
            mayorGasto = categorias[i].totalCentavos;
    }

    printf("Total de categorias: %zu\n", cantidadCategorias);

    printf("Total de gastos analizados: ");
    mostrarMonto(totalGastos);
    printf("\n");

    printf("------------------------------------------\n");

    // Mostrar todas las categorias de mayor gasto
    for (size_t i = 0; i < cantidadCategorias; i++)
    {
        if (categorias[i].totalCentavos == mayorGasto)
        {
            printf("Categoria de mayor gasto: %s\n",
                   categorias[i].nombre);

            printf("Gasto acumulado: ");
            mostrarMonto(mayorGasto);
            printf("\n");
        }
    }

    printf("==========================================\n");
}

// Mostrar todas las categorias
void mostrarCategorias(
    const Movimiento movimientos[],
    size_t cantidad)
{
    mostrarCategoriasPeriodo(
        movimientos,
        cantidad,
        NULL,
        NULL
    );
}

// Mostrar los resultados financieros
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

// Mostrar el resumen de un periodo
static void mostrarPeriodo(
    const Movimiento movimientos[],
    size_t cantidad,
    Fecha inicio,
    Fecha fin)
{
    printf("\nPeriodo: %02d/%02d/%04d al %02d/%02d/%04d\n",
           inicio.dia,
           inicio.mes,
           inicio.anio,
           fin.dia,
           fin.mes,
           fin.anio);

    ResumenFinanciero resumen =
        calcularResumenPeriodo(
            movimientos,
            cantidad,
            inicio,
            fin
        );

    if (resumen.cantidadIngresos +
        resumen.cantidadGastos == 0)
    {
        printf("No hay movimientos en este periodo.\n");
    }

    mostrarTotales(resumen);

    mostrarCategoriasPeriodo(
        movimientos,
        cantidad,
        &inicio,
        &fin
    );

    mostrarDiaMayorGasto(
        movimientos,
        cantidad,
        &inicio,
        &fin
    );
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

        int resultado =
            leerLineaComun(entrada, sizeof(entrada));

        if (resultado == 0)
            return;

        if (resultado == 1 && strcmp(entrada, "0") == 0)
        {
            printf("Reporte cancelado.\n");
            return;
        }

        if (resultado != 1 || !convertirFecha(entrada, &inicio))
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

    mostrarPeriodo(movimientos, cantidad, inicio, fin);
}

// Leer un numero para el reporte
static int leerNumeroReporte(
    const char *mensaje,
    const char *error,
    int maximo,
    int *numero)
{
    int resultado = leerNumeroPositivo(
        mensaje,
        error,
        maximo,
        numero
    );

    if (resultado == -1)
        printf("Reporte cancelado.\n");

    return resultado == 1;
}

// Generar el reporte mensual
void mostrarReporteMensual(
    const Movimiento movimientos[],
    size_t cantidad)
{
    int mes, anio;

    printf("\n==========================================\n");
    printf("             REPORTE MENSUAL\n");
    printf("==========================================\n");

    if (!leerNumeroReporte(
            "Mes (1-12) o 0 para cancelar: ",
            "Mes invalido. Intente nuevamente.",
            12,
            &mes))
    {
        return;
    }

    if (!leerNumeroReporte(
            "Anio (1-9999) o 0 para cancelar: ",
            "Anio invalido. Intente nuevamente.",
            9999,
            &anio))
    {
        return;
    }

    Fecha inicio = {1, mes, anio};

    Fecha fin = {
        diasDelMes(mes, anio),
        mes,
        anio
    };

    mostrarPeriodo(movimientos, cantidad, inicio, fin);
}
