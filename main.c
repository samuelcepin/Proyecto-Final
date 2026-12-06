/*************************************************************************************/
/*                    Programación para mecatrónicos                                 */
/*  Nombre:    Samuel Cepin                                                          */
/*  Matricula: 2024-0566                                                             */
/*  Seccion:   Sabados                                                               */
/*  Practica:  Proyecto Final                                                        */
/*  Fecha:     05/12/2026                                                            */
/*  Link Practica: https://github.com/samuelcepin/Proyecto-Final                     */
/*************************************************************************************/


#include <stdio.h>
#include <string.h>
#include "modelo.h"
#include "movimientos.h"
#include "database.h"

void mostrarMenu(void);

int main(void)
{
    int opcion = -1;
    int caracter;
    char entrada[32];
    char extra;

    Movimiento movimientos[MAX_MOVIMIENTOS];

    size_t cantidad = 0;

    sqlite3 *db = NULL;

    // Abrir la base de datos
    if (!abrirBaseDatos("finanzas.db", &db))
        return 1;

    // Inicializar las tablas
    if (!inicializarBaseDatos(db))
    {
        cerrarBaseDatos(db);
        return 1;
    }

    printf("\nBase de datos inicializada correctamente.\n");

    // Recuperar los movimientos antes de mostrar el menu
    if (!cargarMovimientos(db,
                           movimientos,
                           &cantidad,
                           MAX_MOVIMIENTOS))
    {
        cerrarBaseDatos(db);
        return 1;
    }

    printf("Movimientos recuperados: %zu\n", cantidad);

    do
    {
        mostrarMenu();

        printf("Seleccione una opcion: ");

        if (fgets(entrada, sizeof(entrada), stdin) == NULL)
            break;

        // Descartar entradas demasiado largas
        if (strchr(entrada, '\n') == NULL)
        {
            while ((caracter = getchar()) != '\n' &&
                   caracter != EOF)
            {
            }

            printf("\nEntrada invalida.\n");

            opcion = -1;
            continue;
        }

        // Validar la opcion introducida
        if (sscanf(entrada, " %1d %c", &opcion, &extra) != 1)
        {
            printf("\nEntrada invalida.\n");

            opcion = -1;
            continue;
        }

        switch (opcion)
        {
            case 1:

                if (!registrarIngreso(db,
                                      movimientos,
                                      &cantidad,
                                      MAX_MOVIMIENTOS))
                {
                    printf("\nRegistro cancelado por fin de entrada.\n");
                    opcion = 0;
                }

                break;

            case 2:

                if (!registrarGasto(db,
                                    movimientos,
                                    &cantidad,
                                    MAX_MOVIMIENTOS))
                {
                    printf("\nRegistro cancelado por fin de entrada.\n");
                    opcion = 0;
                }

                break;

            case 3:
                printf("\nReporte semanal.\n");
                break;

            case 4:
                printf("\nReporte mensual.\n");
                break;

            case 5:
                printf("\nEstadisticas financieras.\n");
                break;

            case 6:
                printf("\nConfiguracion del limite mensual.\n");
                break;

            case 0:
                printf("\nGracias por utilizar el sistema.\n");
                break;

            default:
                printf("\nOpcion invalida. Intente nuevamente.\n");
        }

    } while (opcion != 0);

    // Cerrar la base de datos antes de finalizar
    cerrarBaseDatos(db);

    return 0;
}

// Mostrar el menu principal
void mostrarMenu(void)
{
    printf("\n==========================================\n");
    printf("   SISTEMA DE GESTION FINANCIERA PERSONAL\n");
    printf("==========================================\n");
    printf("1. Registrar ingresos\n");
    printf("2. Registrar gastos\n");
    printf("3. Reporte semanal\n");
    printf("4. Reporte mensual\n");
    printf("5. Estadisticas financieras\n");
    printf("6. Configurar limite mensual\n");
    printf("0. Salir\n");
    printf("==========================================\n");
}
