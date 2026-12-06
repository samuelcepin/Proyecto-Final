#ifndef MODELO_H
#define MODELO_H

#define MAX_DESCRIPCION 100
#define MAX_CATEGORIA 40

// Tipos de movimientos financieros
typedef enum
{
    INGRESO = 1,
    GASTO = 2
} TipoMovimiento;

// Estructura para almacenar fechas
typedef struct
{
    int dia;
    int mes;
    int anio;
} Fecha;

// Estructura de un movimiento financiero
typedef struct
{
    long long id;
    TipoMovimiento tipo;
    Fecha fecha;
    char descripcion[MAX_DESCRIPCION];
    char categoria[MAX_CATEGORIA];
    long long montoCentavos;
} Movimiento;

#endif
