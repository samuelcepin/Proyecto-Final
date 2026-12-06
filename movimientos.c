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

    // Eliminar retorno de carro si existe
    size_t longitud = strlen(texto);

    if (longitud > 0 && texto[longitud - 1] == '\r')
        texto[longitud - 1] = '\0';

    return 1;
}

// Registrar un nuevo ingreso
int registrarIngreso(Movimiento movimientos[],
                    size_t *cantidad,
                    size_t capacidad)
{
    Movimiento ingreso = {0};
    char entrada[256];
    int resultado;

    if (*cantidad >= capacidad)
    {
        printf("\nCapacidad de movimientos alcanzada.\n");
        return 1;
    }

    printf("\n==========================================\n");
    printf("          REGISTRO DE INGRESOS\n");
    printf("==========================================\n");

    ingreso.tipo = INGRESO;

    // Solicitar y validar la fecha
    while (1)
    {
        printf("Fecha (DD/MM/AAAA): ");

        resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 &&
            convertirFecha(entrada, &ingreso.fecha))
            break;

        printf("Fecha invalida. Intente nuevamente.\n");
    }

    // Solicitar y validar la descripcion
    while (1)
    {
        printf("Descripcion: ");

        resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 &&
            validarTexto(entrada, MAX_DESCRIPCION))
        {
            strcpy(ingreso.descripcion, entrada);
            break;
        }

        printf("Descripcion invalida. Intente nuevamente.\n");
    }

    // Solicitar y validar el monto
    while (1)
    {
        printf("Monto en RD$: ");

        resultado = leerLinea(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 &&
            convertirMonto(entrada, &ingreso.montoCentavos))
            break;

        printf("Monto invalido. Intente nuevamente.\n");
    }

    // Asignar identificador y categoria
    ingreso.id = (long long)(*cantidad) + 1;

    strcpy(ingreso.categoria, "Ingresos");

    // Guardar el ingreso en el arreglo
    movimientos[*cantidad] = ingreso;

    (*cantidad)++;

    // Mostrar confirmacion
    printf("\nIngreso registrado correctamente.\n");
    printf("ID: %lld\n", ingreso.id);

    printf("Fecha: %02d/%02d/%04d\n",
           ingreso.fecha.dia,
           ingreso.fecha.mes,
           ingreso.fecha.anio);

    printf("Descripcion: %s\n", ingreso.descripcion);

    printf("Monto: RD$ %lld.%02lld\n",
           ingreso.montoCentavos / 100,
           ingreso.montoCentavos % 100);

    printf("Movimientos registrados: %zu\n", *cantidad);

    return 1;
}