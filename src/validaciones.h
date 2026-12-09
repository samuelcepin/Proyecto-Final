#ifndef VALIDACIONES_H
#define VALIDACIONES_H

#include <stddef.h>
#include "modelo.h"

// Monto maximo permitido: mil millones de pesos
#define MAX_MONTO_CENTAVOS 100000000000LL

int esBisiesto(int anio);
int diasDelMes(int mes, int anio);
int validarFecha(Fecha fecha);
int convertirFecha(const char *texto, Fecha *fecha);
int convertirMonto(const char *texto, long long *centavos);
int validarTexto(const char *texto, size_t capacidad);

#endif