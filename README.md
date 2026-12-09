# Sistema de Gestión Financiera Personal

## Información académica

| Información | Detalle |
|---|---|
| Institución | Instituto Tecnológico de las Américas (ITLA) |
| Asignatura | Programación para Mecatrónicos |
| Estudiante | Samuel Rafael Cepín Pérez |
| Matrícula | 2024-0566 |
| Profesor | Wilkins Gabriel Cedano Del Rosario |
| Practica | Proyecto final de programación |

## Descripción

El Sistema de Gestión Financiera Personal es una aplicación de consola
desarrollada en lenguaje C que permite registrar, organizar y analizar
los ingresos y gastos de un usuario.

El programa facilita el control de las finanzas personales mediante
reportes semanales y mensuales, estadísticas financieras, presupuestos
mensuales y alertas cuando los gastos superan los límites establecidos.

La información se almacena de forma permanente utilizando SQLite,
permitiendo recuperar los registros al iniciar nuevamente el programa.

Como funcionalidad adicional, el sistema utiliza libcurl para consultar
la tasa de cambio del dólar estadounidense al peso dominicano mediante
una solicitud HTTP segura a un servicio externo.

## Objetivo general

Desarrollar un sistema de gestión financiera personal mediante la
aplicación de los conocimientos adquiridos durante la asignatura
Programación para Mecatrónicos, utilizando estructuras de datos,
funciones, arreglos, punteros, algoritmos y bibliotecas externas.

## Objetivos específicos

- Registrar ingresos y gastos de manera organizada.
- Validar los datos introducidos por el usuario.
- Almacenar y recuperar información mediante SQLite.
- Generar reportes financieros semanales y mensuales.
- Calcular el total de ingresos, gastos y balance financiero.
- Identificar las categorías de mayor gasto.
- Determinar las fechas de mayor gasto acumulado.
- Configurar límites mensuales de gastos.
- Generar alertas cuando se supere el presupuesto.
- Consultar movimientos mediante algoritmos de búsqueda.
- Ordenar movimientos cronológicamente.
- Consultar tasas de cambio mediante libcurl.
- Comprobar el funcionamiento mediante pruebas automatizadas.

## Funcionalidades

### Registro de ingresos

Permite registrar:

- Fecha del ingreso.
- Descripción.
- Monto monetario.
- Identificador único generado automáticamente.

Los ingresos se almacenan en la categoría Ingresos.

### Registro de gastos

Permite registrar:

- Fecha del gasto.
- Descripción.
- Categoría.
- Monto monetario.
- Identificador único generado automáticamente.

Cada movimiento se valida antes de almacenarse en la base de datos.

### Reporte semanal

Permite consultar los movimientos correspondientes a un período
de siete días consecutivos.

El usuario introduce una fecha inicial y el programa determina
automáticamente la fecha final del período.

El reporte presenta:

- Total de ingresos.
- Total de gastos.
- Balance financiero.
- Cantidad de movimientos.
- Estado financiero.
- Gastos acumulados por categoría.
- Categoría de mayor gasto.
- Día de mayor gasto.

### Reporte mensual

Permite consultar los movimientos de un mes y año determinados.

El sistema calcula automáticamente la cantidad de días del mes,
considerando los años bisiestos.

Presenta las estadísticas correspondientes exclusivamente al
período seleccionado.

### Estadísticas financieras

Calcula los resultados generales de todos los movimientos
registrados en el sistema.

El estado financiero puede ser:

- Superávit: los ingresos superan los gastos.
- Déficit: los gastos superan los ingresos.
- Equilibrio: los ingresos y gastos son iguales.

### Gastos por categoría

Agrupa los gastos pertenecientes a una misma categoría mediante
arreglos de estructuras, búsqueda secuencial y acumuladores.

El sistema identifica todas las categorías que presentan el mayor
gasto acumulado, incluyendo posibles empates.

Los nombres de las categorías se normalizan durante los cálculos
para reducir duplicaciones causadas por mayúsculas ASCII y espacios.

Los datos originales almacenados no se modifican.

### Día de mayor gasto

Agrupa los gastos según sus fechas completas.

El programa determina el día con mayor gasto acumulado y presenta
la cantidad de operaciones correspondientes a esa fecha.

Si varios días presentan el mismo gasto máximo, el sistema muestra
todos los días empatados.

### Límites mensuales

Permite establecer y actualizar presupuestos independientes para
cada mes y año.

El sistema compara los gastos acumulados con el límite establecido
y presenta uno de los siguientes estados:

- Gastos dentro del límite mensual.
- Límite mensual alcanzado.
- Alerta de límite mensual superado.

Las alertas son informativas y no impiden registrar gastos.

Los presupuestos se conservan permanentemente en SQLite.

### Historial financiero

Permite consultar todos los movimientos registrados, mostrando
sus identificadores, fechas, descripciones, categorías y montos.

### Búsqueda de movimientos

Utiliza un algoritmo de búsqueda secuencial para localizar un
movimiento mediante su identificador único.

### Ordenamiento de movimientos

Utiliza el algoritmo de ordenamiento por inserción para organizar
los movimientos cronológicamente.

El ordenamiento se realiza mediante un arreglo de índices,
sin modificar los registros originales de la base de datos.

### Consulta de divisas

Permite consultar la tasa de cambio del dólar estadounidense
(USD) al peso dominicano (DOP).

Esta funcionalidad utiliza:

- libcurl para realizar solicitudes HTTPS.
- SQLite para interpretar la respuesta JSON.
- Estructuras y arreglos para almacenar los datos recibidos.
- Memoria temporal para reutilizar la tasa durante la sesión.

La consulta de divisas es opcional y no modifica la información
financiera del usuario.

Las tasas mostradas son referenciales y no incluyen comisiones
bancarias ni otros cargos.

## Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Lenguaje C | Desarrollo de la aplicación principal |
| GCC | Compilación del código fuente |
| SQLite | Almacenamiento permanente y procesamiento JSON |
| libcurl | Solicitudes HTTP y HTTPS |
| Python | Automatización de pruebas |
| unittest | Organización y ejecución de pruebas |
| Git | Control de versiones |
| GitHub | Almacenamiento del repositorio |
| Visual Studio Code | Desarrollo y edición del código |
| MSYS2 UCRT64 | Entorno de compilación en Windows |

## Conceptos de programación aplicados

Durante el desarrollo del proyecto se aplicaron los siguientes
contenidos:

- Variables y constantes.
- Tipos de datos.
- Operadores aritméticos.
- Operadores relacionales y lógicos.
- Estructuras condicionales.
- Estructuras repetitivas.
- Arreglos unidimensionales.
- Cadenas de caracteres.
- Funciones con parámetros.
- Paso de parámetros por valor y referencia.
- Punteros.
- Enumeraciones.
- Estructuras de datos.
- Estructuras anidadas.
- Arreglos de estructuras.
- Búsqueda secuencial.
- Ordenamiento por inserción.
- Acumuladores y contadores.
- Programación modular.
- Directivas del preprocesador.
- Compilación condicional.
- Bibliotecas externas.
- Manejo de errores.
- Validación de entradas.

## Estructura del proyecto

```text
Proyecto-Final/
|
|-- src/
|   |-- main.c
|   |-- modelo.h
|   |-- validaciones.h
|   |-- validaciones.c
|   |-- movimientos.h
|   |-- movimientos.c
|   |-- database.h
|   |-- database.c
|   |-- resumen.h
|   |-- resumen.c
|   |-- dias.c
|   |-- limites.h
|   |-- limites.c
|   |-- divisas.h
|   |-- divisas.c
|   |-- utilidades.h
|
|-- pruebas/
|   |-- test_modelo.c
|   |-- test_validaciones.c
|   |-- ejecutar_pruebas.py
|   |-- ejecutar_pruebas_divisas.py
|   |-- ejecutar_pruebas_finales.py
|
|-- sqlite/
|   |-- sqlite3.c
|   |-- sqlite3.h
|
|-- build/
|-- .gitignore
|-- README.md
```

El directorio build se genera localmente y no se versiona.
La carpeta sqlite contiene la biblioteca externa SQLite, incluida
para facilitar la compilacion y diferenciada del codigo propio.

## Descripción de los módulos

| Archivo | Responsabilidad |
|---|---|
| main.c | Menú principal y coordinación del sistema |
| modelo.h | Definición de estructuras y tipos de datos |
| validaciones.h / .c | Validación de fechas, montos y textos |
| movimientos.h / .c | Registro de ingresos y gastos |
| database.h / .c | Conexión, almacenamiento y recuperación de datos |
| resumen.h / .c | Reportes y estadísticas financieras |
| dias.c | Agrupación y cálculo del mayor gasto diario |
| limites.h / .c | Presupuestos mensuales y alertas |
| divisas.h / .c | Consulta de tasas de cambio mediante libcurl |
| utilidades.h | Funciones comunes reutilizables |

## Arquitectura del sistema

```mermaid
flowchart TD
    A[Usuario] --> B[Menu principal]
    B --> C[Ingresos y gastos]
    B --> D[Reportes y estadisticas]
    B --> E[Limites mensuales]
    B --> F[Historial y busqueda]
    B --> G[Consulta de divisas]

    C --> H[Validaciones]
    H --> I[SQLite]

    I --> J[Movimientos en memoria]
    C --> J

    J --> D
    J --> E
    J --> F

    E --> I

    G --> K[libcurl]
    K --> L[ExchangeRate-API]
    L --> M[Respuesta JSON]
    M --> N[Procesamiento con SQLite]
    N --> O[Tasa de cambio]

    D --> P[Resultados en consola]
    E --> P
    F --> P
    O --> P
```

## Base de datos

El sistema utiliza una base de datos local llamada finanzas.db.

La base de datos se crea automáticamente al ejecutar el programa
desde una carpeta que todavía no contiene dicho archivo.

### Tabla movimientos

| Campo | Tipo | Descripción |
|---|---|---|
| id | INTEGER | Identificador único |
| tipo | INTEGER | Tipo de movimiento: ingreso o gasto |
| fecha | TEXT | Fecha en formato AAAA-MM-DD |
| descripcion | TEXT | Descripción del movimiento |
| categoria | TEXT | Categoría del movimiento |
| monto_centavos | INTEGER | Monto almacenado en centavos |

### Tabla limites_mensuales

| Campo | Tipo | Descripción |
|---|---|---|
| mes | INTEGER | Mes del presupuesto |
| anio | INTEGER | Año del presupuesto |
| limite_centavos | INTEGER | Límite almacenado en centavos |

La tabla de límites utiliza una clave primaria compuesta por
el mes y el año.

### Precisión monetaria

Los valores monetarios se almacenan como números enteros de
tipo long long en lenguaje C y como INTEGER en SQLite.

Por ejemplo:

| Monto | Valor almacenado |
|---|---:|
| RD$ 100.00 | 10000 |
| RD$ 500.05 | 50005 |
| RD$ 0.01 | 1 |

Esta representación evita los errores de redondeo asociados
con el uso de números de punto flotante en las operaciones
financieras.

## Requisitos de instalación

Para ejecutar el proyecto se necesita:

- Compilador GCC con soporte para C11.
- Python 3.
- Git.
- Archivos sqlite3.c y sqlite3.h.
- SQLite 3.38.0 o superior para la funcionalidad JSON.
- libcurl para la consulta opcional de divisas.

Versiones de las bibliotecas utilizadas en el entorno de desarrollo:

- SQLite 3.54.1.
- libcurl 8.15.0.

## Compilación y ejecución

### Versión normal

Desde la carpeta principal del proyecto:

```bash
mkdir -p build
```

Compilar SQLite:

```bash
gcc -DSQLITE_OMIT_LOAD_EXTENSION -c sqlite/sqlite3.c \
    -o build/sqlite3.o
```

Compilar el programa:

```bash
gcc -std=c11 -Wall -Wextra -I sqlite \
    src/main.c src/movimientos.c src/validaciones.c src/database.c \
    src/resumen.c src/dias.c src/limites.c build/sqlite3.o \
    -o build/finanzas.exe
```

Ejecutar:

```bash
./build/finanzas.exe
```

### Versión con libcurl

La siguiente compilación requiere tener libcurl instalado
y haber compilado previamente sqlite3.o.

```bash
gcc -std=c11 -Wall -Wextra -DCON_LIBCURL -I sqlite \
    src/main.c src/movimientos.c src/validaciones.c src/database.c \
    src/resumen.c src/dias.c src/limites.c src/divisas.c build/sqlite3.o \
    -lcurl -o build/finanzas_divisas.exe
```

Ejecutar:

```bash
./build/finanzas_divisas.exe
```

La directiva CON_LIBCURL activa la opción de consulta de divisas
sin afectar las funcionalidades principales del sistema.

## Menú principal

```text
==========================================
   SISTEMA DE GESTION FINANCIERA PERSONAL
==========================================
1. Registrar ingresos
2. Registrar gastos
3. Reporte semanal
4. Reporte mensual
5. Estadisticas financieras
6. Configurar limite mensual
7. Consultar historial financiero
8. Buscar movimiento por ID
9. Ordenar movimientos por fecha
D. Consultar tasa de cambio USD/DOP
0. Salir
==========================================
```

La opción D aparece únicamente en la versión compilada
con soporte para libcurl.

## Ejemplo de funcionamiento

Supongamos que un usuario registra los siguientes movimientos:

| Fecha | Tipo | Descripción | Monto |
|---|---|---|---:|
| 01/12/2026 | Ingreso | Salario | RD$ 25000.00 |
| 05/12/2026 | Gasto | Compra de alimentos | RD$ 1500.00 |
| 06/12/2026 | Gasto | Transporte | RD$ 500.00 |
| 05/12/2026 | Gasto | Compra adicional | RD$ 1000.00 |

Resultado financiero esperado:

```text
==========================================
          ESTADISTICAS FINANCIERAS
==========================================
Total de ingresos: RD$ 25000.00
Total de gastos: RD$ 3000.00
------------------------------------------
Balance financiero: RD$ 22000.00
------------------------------------------
Cantidad de ingresos: 1
Cantidad de gastos: 3
Total de movimientos: 4
Estado financiero: Superavit.
==========================================
```

Si ambas compras pertenecen a la categoría alimentacion:

```text
Categoria de mayor gasto: alimentacion
Gasto acumulado: RD$ 2500.00

Dia de mayor gasto: 05/12/2026
Gasto acumulado del dia: RD$ 2500.00
Cantidad de gastos del dia: 2
```

Si el límite mensual establecido es de RD$ 2500.00:

```text
CONTROL DEL LIMITE MENSUAL (12/2026)

Limite mensual: RD$ 2500.00
Gastos acumulados: RD$ 3000.00

ALERTA: Limite mensual superado.
Exceso del limite: RD$ 500.00
```

Los datos anteriores son ficticios y se presentan únicamente
para demostrar el funcionamiento esperado del programa.

## Validación de datos

El sistema verifica:

- Fechas inexistentes.
- Meses y años fuera del rango permitido.
- Años bisiestos.
- Montos negativos.
- Montos iguales a cero.
- Montos con más de dos posiciones decimales.
- Entradas excesivamente largas.
- Descripciones y categorías vacías.
- Opciones incorrectas del menú.
- Identificadores de movimientos inválidos.
- Capacidad máxima de almacenamiento en memoria.
- Errores de almacenamiento y recuperación.
- Respuestas inválidas del servicio de divisas.

## Pruebas automatizadas

Se utiliza Python exclusivamente para automatizar la compilación,
ejecución y comprobación del programa desarrollado en C.

Las pruebas crean bases de datos temporales independientes
de la base de datos utilizada por el usuario.

### Pruebas financieras

```bash
python pruebas/ejecutar_pruebas.py
```

Esta suite contiene 83 pruebas que abarcan:

- Menú principal.
- Estructuras de datos.
- Validaciones.
- Registro de ingresos y gastos.
- Persistencia con SQLite.
- Historial financiero.
- Búsqueda y ordenamiento.
- Estadísticas financieras.
- Reportes semanales y mensuales.
- Gastos por categoría.
- Día de mayor gasto.
- Límites mensuales.

### Pruebas de libcurl

```bash
python pruebas/ejecutar_pruebas_divisas.py
```

Esta suite contiene 8 pruebas relacionadas con:

- Consulta de tasas de cambio.
- Validación de respuestas JSON.
- Manejo de errores HTTP.
- Reutilización de datos en memoria.
- Conservación de los registros financieros.

Las respuestas del servicio externo se simulan mediante un
servidor HTTP local, permitiendo ejecutar las pruebas sin
depender de una conexión a Internet.

### Pruebas finales

```bash
python pruebas/ejecutar_pruebas_finales.py
```

El ejecutor final reúne las pruebas financieras, las pruebas
de libcurl y 10 pruebas adicionales de integridad y estabilidad.

| Grupo | Cantidad |
|---|---:|
| Pruebas financieras | 83 |
| Pruebas de libcurl | 8 |
| Pruebas finales adicionales | 10 |
| Total | 101 |

Para ejecutar las pruebas sin libcurl:

```bash
python pruebas/ejecutar_pruebas_finales.py --sin-divisas
```

Esta opción ejecuta 93 pruebas.

El resultado satisfactorio esperado de la suite completa es:

```text
Ran 101 tests

OK
```

## Seguridad e integridad de los datos

El sistema incorpora las siguientes medidas:

- Consultas SQL parametrizadas.
- Validación de los datos antes de almacenarlos.
- Restricciones en las tablas de SQLite.
- Verificación de la capacidad de los arreglos.
- Comprobación de los resultados de las operaciones.
- Conservación del historial original durante el ordenamiento.
- Validación de certificados HTTPS.
- Límites de tiempo en las conexiones externas.
- Control del tamaño de las respuestas HTTP.
- Pruebas independientes de integridad de la base de datos.

La consulta de divisas no transmite los registros financieros
del usuario al servicio externo.

La base de datos local no se incluye en GitHub.

El sistema no incorpora autenticación ni cifrado de la base
de datos, por lo que el archivo finanzas.db debe conservarse
en una ubicación segura.


