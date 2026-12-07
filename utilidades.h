#ifndef UTILIDADES_H
#define UTILIDADES_H

#include <stdio.h>
#include <string.h>
#include "modelo.h"

// Convertir una fecha en un numero comparable
static inline long claveFecha(Fecha fecha)
{
    return fecha.anio * 10000L +
           fecha.mes * 100L +
           fecha.dia;
}

// Mostrar un monto monetario en centavos
static inline void mostrarMonto(long long centavos)
{
    if (centavos < 0)
    {
        printf("-RD$ %lld.%02lld",
               -(centavos / 100),
               -(centavos % 100));
    }
    else
    {
        printf("RD$ %lld.%02lld",
               centavos / 100,
               centavos % 100);
    }
}

// Leer una linea y controlar su longitud
// 1: entrada correcta, 0: fin de entrada, -1: entrada extensa
static inline int leerLineaComun(
    char entrada[],
    int capacidad)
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

// Leer un numero entero positivo
// 1: correcto, 0: fin de entrada, -1: cancelado
static inline int leerNumeroPositivo(
    const char *mensaje,
    const char *error,
    int maximo,
    int *numero)
{
    char entrada[64];

    while (1)
    {
        printf("%s", mensaje);

        int resultado =
            leerLineaComun(entrada, sizeof(entrada));

        if (resultado == 0)
            return 0;

        if (resultado == 1 && strcmp(entrada, "0") == 0)
            return -1;

        size_t longitud = strlen(entrada);

        if (resultado == 1 &&
            longitud > 0 &&
            longitud <= 4 &&
            strspn(entrada, "0123456789") == longitud)
        {
            int valor = 0;

            for (size_t i = 0; i < longitud; i++)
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

#endif
