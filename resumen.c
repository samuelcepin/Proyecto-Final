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

// Leer una entrada y controlar su longitud
static int leerEntrada(char entrada[], int capacidad)
{
    if (fgets(entrada, capacidad, stdin) == NULL)
        return 0;

    char *salto = strchr(entrada, '\n');

    if (salto == NULL)
    {
        int caracter;

        while ((caracter = getchar()) != '\n' &&
               caracter != EOF)
        {
        }

        return -1;
    }

    *salto = '\0';

    if (salto > entrada && salto[-1] == '\r')
        salto[-1] = '\0';

    return 1;
}

// Mostrar el resumen de cualquier periodo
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

        int resultado = leerEntrada(entrada, sizeof(entrada));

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

// Leer y validar un numero entero positivo
static int leerNumero(const char *mensaje,
                      const char *error,
                      int maximo,
                      int *numero)
{
    char entrada[64];

    while (1)
    {
        printf("%s", mensaje);

        int resultado = leerEntrada(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 && strcmp(entrada, "0") == 0)
        {
            printf("Reporte cancelado.\n");
            return 0;
        }

        if (resultado == 1 &&
            strlen(entrada) > 0 &&
            strlen(entrada) <= 4 &&
            strspn(entrada, "0123456789") == strlen(entrada))
        {
            int valor = 0;

            // Convertir los caracteres en un numero
            for (size_t i = 0; entrada[i] != '\0'; i++)
            {
                valor = valor * 10 + entrada[i] - '0';
            }

            if (valor >= 1 && valor <= maximo)
            {
                *numero = valor;
                return 1;
            }
        }

        printf("%s\n", error);
    }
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

    // Solicitar y validar el mes
    if (!leerNumero(
            "Mes (1-12) o 0 para cancelar: ",
            "Mes invalido. Intente nuevamente.",
            12,
            &mes))
    {
        return;
    }

    // Solicitar y validar el anio
    if (!leerNumero(
            "Anio (1-9999) o 0 para cancelar: ",
            "Anio invalido. Intente nuevamente.",
            9999,
            &anio))
    {
        return;
    }

    // Determinar las fechas del periodo
    Fecha inicio = {1, mes, anio};

    Fecha fin = {
        diasDelMes(mes, anio),
        mes,
        anio
    };

    mostrarPeriodo(movimientos, cantidad, inicio, fin);
}