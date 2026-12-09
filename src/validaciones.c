#include <ctype.h>
#include <string.h>
#include "validaciones.h"

// Comprobar si un caracter es numerico
static int esDigito(char c)
{
    return c >= '0' && c <= '9';
}

// Determinar si un anio es bisiesto
int esBisiesto(int anio)
{
    return anio % 400 == 0 ||
           (anio % 4 == 0 && anio % 100 != 0);
}

// Determinar la cantidad de dias de un mes
int diasDelMes(int mes, int anio)
{
    const int dias[] = {
        31, 28, 31, 30, 31, 30,
        31, 31, 30, 31, 30, 31
    };

    if (mes < 1 || mes > 12 || anio < 1 || anio > 9999)
        return 0;

    if (mes == 2 && esBisiesto(anio))
        return 29;

    return dias[mes - 1];
}

// Validar una estructura de fecha
int validarFecha(Fecha fecha)
{
    return fecha.dia >= 1 &&
           fecha.dia <= diasDelMes(fecha.mes, fecha.anio);
}

// Convertir una cadena DD/MM/AAAA en una fecha
int convertirFecha(const char *texto, Fecha *fecha)
{
    Fecha temporal;

    if (texto == NULL || fecha == NULL || strlen(texto) != 10)
        return 0;

    for (int i = 0; i < 10; i++)
    {
        if (i == 2 || i == 5)
        {
            if (texto[i] != '/')
                return 0;
        }
        else if (!esDigito(texto[i]))
            return 0;
    }

    temporal.dia = (texto[0] - '0') * 10 + texto[1] - '0';
    temporal.mes = (texto[3] - '0') * 10 + texto[4] - '0';
    temporal.anio = 0;

    for (int i = 6; i < 10; i++)
        temporal.anio = temporal.anio * 10 + texto[i] - '0';

    if (!validarFecha(temporal))
        return 0;

    *fecha = temporal;

    return 1;
}

// Convertir un monto monetario en centavos
int convertirMonto(const char *texto, long long *centavos)
{
    long long pesos = 0;
    int fraccion = 0;

    const long long maxPesos = MAX_MONTO_CENTAVOS / 100;

    if (texto == NULL || centavos == NULL || !esDigito(*texto))
        return 0;

    while (esDigito(*texto))
    {
        int digito = *texto - '0';

        // Evitar montos superiores al limite
        if (pesos > (maxPesos - digito) / 10)
            return 0;

        pesos = pesos * 10 + digito;
        texto++;
    }

    // Permitir punto o coma decimal
    if (*texto == '.' || *texto == ',')
    {
        texto++;

        if (!esDigito(*texto))
            return 0;

        fraccion = (*texto - '0') * 10;
        texto++;

        if (esDigito(*texto))
        {
            fraccion += *texto - '0';
            texto++;
        }
    }

    if (*texto != '\0')
        return 0;

    long long total = pesos * 100 + fraccion;

    if (total <= 0 || total > MAX_MONTO_CENTAVOS)
        return 0;

    *centavos = total;

    return 1;
}

// Validar descripciones y categorias
int validarTexto(const char *texto, size_t capacidad)
{
    int contieneTexto = 0;

    if (texto == NULL || strlen(texto) >= capacidad)
        return 0;

    for (size_t i = 0; texto[i] != '\0'; i++)
    {
        unsigned char c = (unsigned char)texto[i];

        if (iscntrl(c))
            return 0;

        if (!isspace(c))
            contieneTexto = 1;
    }

    return contieneTexto;
}
