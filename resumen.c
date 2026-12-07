#include <stdio.h>
#include <string.h>
#include "resumen.h"
#include "validaciones.h"
#include "movimientos.h"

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

// Normalizar el nombre de una categoria
static void normalizarCategoria(const char *origen,
                                char destino[])
{
    size_t j = 0;
    int espacioPendiente = 0;

    for (size_t i = 0; origen[i] != '\0'; i++)
    {
        char caracter = origen[i];

        // Ignorar espacios iniciales y repetidos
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

        // Convertir mayusculas ASCII a minusculas
        if (caracter >= 'A' && caracter <= 'Z')
            caracter = caracter - 'A' + 'a';

        destino[j++] = caracter;
    }

    destino[j] = '\0';
}

// Agrupar y mostrar las categorias de mayor gasto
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
        // Ignorar los ingresos
        if (movimientos[i].tipo != GASTO)
            continue;

        // Filtrar por fechas cuando exista un periodo
        if (inicio != NULL && fin != NULL)
        {
            long actual = claveFecha(movimientos[i].fecha);

            if (actual < claveFecha(*inicio) ||
                actual > claveFecha(*fin))
            {
                continue;
            }
        }

        char nombre[MAX_CATEGORIA];

        normalizarCategoria(
            movimientos[i].categoria,
            nombre
        );

        size_t j;

        // Buscar si la categoria ya existe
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

        // Acumular el gasto en su categoria
        categorias[j].totalCentavos +=
            movimientos[i].montoCentavos;

        categorias[j].cantidadGastos++;

        totalGastos += movimientos[i].montoCentavos;
    }

    // Comprobar si existen gastos
    if (cantidadCategorias == 0)
    {
        printf("No hay gastos para analizar.\n");
        return;
    }

    // Mostrar los resultados de cada categoria
    for (size_t i = 0; i < cantidadCategorias; i++)
    {
        printf("Categoria: %s\n", categorias[i].nombre);

        printf("Total acumulado: ");
        mostrarMonto(categorias[i].totalCentavos);
        printf("\n");

        printf("Cantidad de gastos: %zu\n",
               categorias[i].cantidadGastos);

        printf("------------------------------------------\n");

        // Determinar el mayor monto acumulado
        if (categorias[i].totalCentavos > mayorGasto)
            mayorGasto = categorias[i].totalCentavos;
    }

    printf("Total de categorias: %zu\n", cantidadCategorias);

    printf("Total de gastos analizados: ");
    mostrarMonto(totalGastos);
    printf("\n");

    printf("------------------------------------------\n");

    // Mostrar todas las categorias empatadas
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

// Mostrar las categorias de todos los movimientos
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

    // Mostrar ingresos, gastos y balance
    mostrarTotales(resumen);

    // Mostrar los gastos por categoria
    mostrarCategoriasPeriodo(
        movimientos,
        cantidad,
        &inicio,
        &fin
    );

    // Mostrar el dia de mayor gasto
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

