#include <stdio.h>
#include <string.h>
#include "movimientos.h"
#include "validaciones.h"

// Leer una linea y controlar su longitud
static int leerLinea(char *texto, int capacidad)
{
    int caracter;
    char *salto;

    if (fgets(texto, capacidad, stdin) == NULL)
        return 0;

    salto = strchr(texto, '\n');

    if (salto == NULL)
    {
        while ((caracter = getchar()) != '\n' &&
               caracter != EOF)
        {
        }

        return -1;
    }

    *salto = '\0';

    size_t longitud = strlen(texto);

    if (longitud > 0 && texto[longitud - 1] == '\r')
        texto[longitud - 1] = '\0';

    return 1;
}

// Funcion comun para registrar ingresos y gastos
static int registrarMovimiento(Movimiento movimientos[],
                               size_t *cantidad,
                               size_t capacidad,
                               TipoMovimiento tipo)
{
    Movimiento movimiento = {0};
    char entrada[256];
    int resultado;

    if (*cantidad >= capacidad)
    {
        printf("\nCapacidad de movimientos alcanzada.\n");
        return 1;
    }

    movimiento.tipo = tipo;

    printf("\n==========================================\n");

    printf("          REGISTRO DE %s\n",
           tipo == INGRESO ? "INGRESOS" : "GASTOS");

    printf("==========================================\n");

    // Solicitar la fecha
    while (1)
    {
        printf("Fecha (DD/MM/AAAA): ");

        resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 &&
            convertirFecha(entrada, &movimiento.fecha))
            break;

        printf("Fecha invalida. Intente nuevamente.\n");
    }

    // Solicitar la descripcion
    while (1)
    {
        printf("Descripcion: ");

        resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 &&
            validarTexto(entrada, MAX_DESCRIPCION))
        {
            strcpy(movimiento.descripcion, entrada);
            break;
        }

        printf("Descripcion invalida. Intente nuevamente.\n");
    }

    // Solicitar categoria solamente para los gastos
    if (tipo == GASTO)
    {
        while (1)
        {
            printf("Categoria: ");

            resultado = leerLinea(entrada, sizeof(entrada));

            if (resultado == 0)
                return 0;

            if (resultado == 1 &&
                validarTexto(entrada, MAX_CATEGORIA))
            {
                strcpy(movimiento.categoria, entrada);
                break;
            }

            printf("Categoria invalida. Intente nuevamente.\n");
        }
    }
    else
    {
        strcpy(movimiento.categoria, "Ingresos");
    }

    // Solicitar el monto
    while (1)
    {
        printf("Monto en RD$: ");

        resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 &&
            convertirMonto(entrada, &movimiento.montoCentavos))
            break;

        printf("Monto invalido. Intente nuevamente.\n");
    }

    // Guardar solamente cuando todos los datos son validos
    movimiento.id = (long long)(*cantidad) + 1;

    movimientos[*cantidad] = movimiento;

    (*cantidad)++;

    // Mostrar la confirmacion
    printf("\n%s registrado correctamente.\n",
           tipo == INGRESO ? "Ingreso" : "Gasto");

    printf("ID: %lld\n", movimiento.id);

    printf("Fecha: %02d/%02d/%04d\n",
           movimiento.fecha.dia,
           movimiento.fecha.mes,
           movimiento.fecha.anio);

    printf("Descripcion: %s\n", movimiento.descripcion);

    if (tipo == GASTO)
        printf("Categoria: %s\n", movimiento.categoria);

    printf("Monto: RD$ %lld.%02lld\n",
           movimiento.montoCentavos / 100,
           movimiento.montoCentavos % 100);

    printf("Movimientos registrados: %zu\n", *cantidad);

    return 1;
}

// Registrar un ingreso
int registrarIngreso(Movimiento movimientos[],
                    size_t *cantidad,
                    size_t capacidad)
{
    return registrarMovimiento(movimientos,
                               cantidad,
                               capacidad,
                               INGRESO);
}

// Registrar un gasto
int registrarGasto(Movimiento movimientos[],
                  size_t *cantidad,
                  size_t capacidad)
{
    return registrarMovimiento(movimientos,
                               cantidad,
                               capacidad,
                               GASTO);
}
