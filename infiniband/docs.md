## links de interes:

- https://people.cs.pitt.edu/~jacklange/teaching/cs1652-f18/lectures/infiniband.pdf
- https://github.com/singgel/AI_LINE/tree/master
- https://fricke.co.uk/Teaching/CS491_2024/Assignments/HPC_Project1.pdf
- https://icl.utk.edu/hpl/faq/index.html
- https://hpl-calculator.net/
- https://www.netlib.org/benchmark/hpl/algorithm.html

## Entendiendeo HPL.dat



**HPL** resuelve un sistema de ecuaciones lineales densas:

$$
Ax = b
$$

Donde:

- A: Matriz cuadrada de coeficientes aleatorios (N x N)
- x: Vector de incógnitas (N x 1)
- b: Vector de términos independientes (N x 1)


Primero se computa la factorización $LU$ de la matriz aumentada $[A | b]$ que tiene $N$ filas y $N+1$ columnas que durante la eliminación gaussiana se transforma en $[L, U | y]$ o $[[L,U]y]$

- $L$ es una matriz triangular inferior
- $U$ es una matriz triangular superior
- $y$ es el vector transformado que resulta de aplicar las mismas operaciones sobre $b$

### P y Q

En el benchmark HPL, **P** y **Q** representan las dimensiones de la malla bidimensional de procesos ($P \times Q$) que se utiliza para distribuir y resolver la matriz de coeficientes de forma paralela

- **P (Ps):** Define el número de filas de procesos en la malla activa de MPI.
- **Q (Qs):** Define el número de columnas de procesos en la malla activa de MPI.

- El producto $P \times Q$ representa la cantidad total de procesos MPI que utilizará el benchmark para realizar los cálculos.

Distribución Cíclica por Bloques (Block-Cyclic)HPL divide la matriz de coeficientes ($N \times N$) en bloques más pequeños de tamaño $NB \times NB$. 
Estos bloques se "reparten" de manera cíclica sobre la malla $P \times Q$ en ambas dimensiones de la matriz. 
Esto asegura que el trabajo se distribuya equitativamente y el sistema sea escalable.

Ejemplo de distribución de bloques con una malla de procesos de $2 \times 3$ ($P=2, Q=3$):   

    Bloques de la Matriz (columnas)
        0     1     2     3     4     5
        +-----+-----+-----+-----+-----+-----+
    0 | P0  | P1  | P2  | P0  | P1  | P2  |  <- Fila de procesos 0 (P0, P1, P2)
        +-----+-----+-----+-----+-----+-----+
    1 | P3  | P4  | P5  | P3  | P4  | P5  |  <- Fila de procesos 1 (P3, P4, P5)
        +-----+-----+-----+-----+-----+-----+
    2 | P0  | P1  | P2  | P0  | P1  | P2  |  <- El ciclo se repite
        +-----+-----+-----+-----+-----+-----+
    3 | P3  | P4  | P5  | P3  | P4  | P5  |
        +-----+-----+-----+-----+-----+-----+

### Matriz NXN y batchs NB

Si calculamos cuántos bloques de estos caben a lo largo de la matriz: $$\text{Bloques por dimensión} = \frac{N}{NB} = \frac{14616}{232} = 63\text{ bloques}$$Tu matriz de $14616 \times 14616$ se convierte en un tablero de $63 \times 63$ bloques grandes. 

Se devide la matriz original en pequeñas submatrices para ser procesadas, cada una de tamaño $NB \times NB$.


     |<----------------------- Matriz Completa (N = 14616) ----------------------->|
      
      +------------+------------+------------+     +------------+
      | Bloque 0,0 | Bloque 0,1 | Bloque 0,2 | ... | Bloque 0,62|  ^
      |  (NBxNB)   |  (NBxNB)   |  (NBxNB)   |     |  (NBxNB)   |  |
      +------------+------------+------------+     +------------+  |
      | Bloque 1,0 | Bloque 1,1 | Bloque 1,2 |     | Bloque 1,62|  |
      |  (NBxNB)   |  (NBxNB)   |  (NBxNB)   |     |  (NBxNB)   |  | Matriz de 
      +------------+------------+------------+     +------------+  | N elementos
      |    ...     |    ...     |    ...     |     |    ...     |  |
      +------------+------------+------------+     +------------+  |
      | Bloque 62,0| Bloque 62,1| Bloque 62,2| ... |Bloque 62,62|  |
      |  (NBxNB)   |  (NBxNB)   |  (NBxNB)   |     |  (NBxNB)   |  v
      +------------+------------+------------+     +------------+
      |<--- NB --->|
        (232 elem.)

Cada uno de estos nuevos bloques serán asignados a los respectivos procesos ($P0$, $P1$ ...) como se muentra mas arriba.


### PMAP

Veamos el siguiente ejemplo, donde hay 8 procesos y se define $P=2$, $Q=4$ y tenemos 2 nodos de computo A y B respectivamente:

                Columna 0   Columna 1   Columna 2   Columna 3
            +-----------+-----------+-----------+-----------+
    Fila 0 -> | Proceso 0 | Proceso 1 | Proceso 2 | Proceso 3 |
            +-----------+-----------+-----------+-----------+
    Fila 1 -> | Proceso 4 | Proceso 5 | Proceso 6 | Proceso 7 |
            +-----------+-----------+-----------+-----------+

- Opción 0: Row-major (Mapeo por Filas)
  - Los procesos se sientan en la rejilla llenando primero las filas (de izquierda a derecha y luego hacia abajo)
  - Nodo Físico A ejecuta los procesos: [0, 1, 2, 3].
  - Nodo Físico B ejecuta los procesos: [4, 5, 6, 7].
  - Ventaja: Los procesos se comunican usando la RAM.

- Opción 1: Column-major (Mapeo por Columnas)
  - Los procesos se sientan en la rejilla llenando primero las columnas (de arriba a abajo y luego hacia la derecha)
  - Toda la Fila 0 de la rejilla (procesos [0, 1, 2, 3]) vive junta dentro del mismo Nodo A.
  - Toda la Fila 1 de la rejilla (procesos [4, 5, 6, 7]) vive junta dentro del mismo Nodo B.
  - Desventaja: cuello de botella en la red de interconexion entre A y B.

## Hardware ejemplo

![Hardware](img/topologia.png)

> Comandos utiles para ver arquitectura:

> lstopo  

> lstopo --of ascii 

> lstopo --of png > topologia.png


## Ejemplo HPL.dat
ejemplo:

```bash
 1)    |  HPLinpack benchmark input file
 2)    |  Innovative Computing Laboratory, University of Tennessee
 3)    |  HPL.out      output file name (if any)
 4)    |  6            device out (6=stdout,7=stderr,file)
 5)    |  1            # of problems sizes (N)
 6)    |  14616        Ns
 7)    |  1            # of NBs
 8)    |  232          NBs
 9)    |  0            PMAP process mapping (0=Row-,1=Column-major)
10)    |  1            # of process grids (P x Q)
11)    |  2            Ps
12)    |  4            Qs
13)    |  16.0         threshold
14)    |  1            # of panel fact
15)    |  2            PFACTs (0=left, 1=Crout, 2=Right)
16)    |  1            # of recursive stopping criterium
17)    |  4            NBMINs (>= 1)
18)    |  1            # of panels in recursion
19)    |  2            NDIVs
20)    |  1            # of recursive panel fact.
21)    |  2            RFACTs (0=left, 1=Crout, 2=Right)
22)    |  1            # of broadcast
23)    |  2            BCASTs (0=1rg,1=1rM,2=2rg,3=2rM,4=Lng,5=LnM)
24)    |  1            # of lookahead depth
25)    |  1            DEPTHs (>=0)
26)    |  1            SWAP (0=bin-exch,1=long,2=mix)
27)    |  64           swapping threshold
28)    |  0            L1 in (0=transposed,1=no-transposed) form
29)    |  0            U  in (0=transposed,1=no-transposed) form
30)    |  1            Equilibration (0=no,1=yes)
31)    |  8            memory alignment in double (> 0)
```



### Líneas de Encabezado y Salida
*   **Líneas 1 y 2:**
    *   Son líneas de **comentario/resumen**. El ejecutable no las utiliza para cálculos, sirven para que el usuario identifique el contenido del archivo.
*   **(Línea 3):** 
    *   **HPL.out:** Nombre del archivo de salida donde se guardarán los resultados si se elige la redirección a archivo.
*   **(Línea 4):** 
    *   **6:** Indica el dispositivo de salida. El valor **6** dirige los resultados a la salida estándar (`stdout`), el 7 a la de error (`stderr`) y cualquier otro valor los guarda en el archivo especificado en la línea 3.

### Tamaño del Problema (N)
*   **(Línea 5):** 
    *   **1:** Cantidad de tamaños de problema $N$ que se van a ejecutar (máximo 20).
*   **(Línea 6):** 
    *   **14616:** Es la dimensión de la matriz cuadrada ($N \times N$). 
    *   **Detalle matemático:** El uso de memoria principal es aproximadamente $N^2 \times 8$ bytes (para precisión doble).
    *   Para $N = 14616$: $14616^2 \times 8 \approx 1.71$ GB. 
    *   **Nota sobre los 16GB:** Las fuentes sugieren usar el **80% de la memoria disponible** para maximizar el rendimiento. Si el sistema tiene 16GB totales y se usa un solo proceso, este N es pequeño; sin embargo, si se distribuye en una malla de procesos, el cálculo debe considerar la memoria agregada de los nodos.






### Tamaño de Bloque (NB)
*   **(Línea 7):** 
    *   **1:** Cantidad de tamaños de bloque $NB$ a probar.
*   **(Línea 8):** 
    *   **232:** Define la granularidad computacional y la distribución de datos. 
    *   HPL divide la matriz en bloques de $NB \times NB$ para el equilibrio de carga y la reutilización de datos en la memoria caché.
    *   Un valor muy pequeño aumenta el número de mensajes; un valor muy grande perjudica el balance de carga. Los valores óptimos suelen estar entre 32 y 256.

### Mapeo y Malla de Procesos (P x Q)
*   **(Línea 9):** 
    - **0:** Mapeo de procesos MPI (PMAP). **0** significa mapeo por filas (**Row-major**), que es el recomendado habitualmente.
*   **(Línea 10):** 
    - **1:** Cantidad de configuraciones de mallas de procesos a probar.
*   **(Línea 11 - Ps):** 
    - **2** y **(Línea 12 - Qs):** **4:** Define una malla de $P \times Q = 2 \times 4 = 8$ procesos MPI totales.
    *   **Detalle matemático:** HPL funciona mejor cuando la malla es casi cuadrada, preferiblemente con $Q \ge P$ en una proporción de 1:k (donde $k$ es 1, 2 o 3).
    *   **Arte ASCII de la Malla (2x4):**
      ```
      Fila 0: [Proc 0] [Proc 1] [Proc 2] [Proc 3]
      Fila 1: [Proc 4] [Proc 5] [Proc 6] [Proc 7]
      ```




### Parámetros Algorítmicos
*   **(Línea 13):** 
    *   **16.0:** Umbral (**threshold**) para los residuos. Si el residuo de la solución es mayor a este valor, el test se marca como fallido (aunque valores menores a 10^6 suelen ser correctos).

    Ejemplo:

    $$
    \frac{||Ax-b||_{\infty}}{\epsilon \cdot (||A||_{\infty} \cdot ||x||_{\infty} + ||b||_{\infty}) \cdot N} = 4.64262221e-03 < \text{theshold}
    $$



*   **(Líneas 14-21) Factorización de Paneles:**
    *   **(Línea 14):** 
        *   **PFACTs (2): (Panel FACTorization)** Método de factorización. 0=izquierda, 1=Crout, **2=derecha**.
    *   **(Línea 15):** **NBMINs (4):** Detalle de parada recursiva. La recursión se detiene cuando el panel tiene $\le 4$ columnas.
    *   **(Línea 16):** 
        *   **NDIVs (2):** Divide el panel en **2** subpaneles en cada paso de la recursión.
            (Un subpanel tiene ancho NB y de largo $M<N$ y puede ser como minimo $NBMIN$)
    *   **(Línea 17):** 
        *   **RFACTs (2): (Recursive FACTorization)** Variante de factorización recursiva. El valor **2** indica el algoritmo de "mirada a la derecha" (**right-looking**).
*   **(Líneas 22-23) Broadcast:**
    *   **(Línea 22):** **2 (BCASTs):** Algoritmo de difusión del panel. El valor **2** corresponde a un **anillo virtual de dos niveles** (2rg).
*   **(Líneas 24-25) Lookahead:**
    *   **(Línea 24):** **1 (DEPTHs):** Profundidad de "mirada hacia adelante". Un valor de **1** significa que el siguiente panel se empieza a factorizar inmediatamente después de actualizarse, lo cual suele dar el mejor rendimiento en grandes problemas.

### Gestión de Memoria y Swap
*   **(Línea 26):** 
    - **SWAP (1):** Algoritmo de intercambio de filas. **1** indica el método "**long**" o "spread-roll", más eficiente para problemas grandes.
*   **(Línea 27):** 
    - **64:** Umbral de intercambio. Solo se activa si se usa el modo "mix" (2) en la línea anterior.
*   **(Líneas 28-29) Forma de Matrices L1 y U:**
    
*   **(Línea 28):** 
    - **0:** Indica que las matrices se almacenan en forma **no transpuesta**. Es la opción recomendada para la mayoría de las librerías BLAS.
*   **(Línea 30):** 
    - **Equilibration (1):** Activa (**1=yes**) la fase de equilibrado de la matriz para mejorar la estabilidad numérica.
*   **(Línea 31):** 
    - **Memory Alignment (8):** Alineación de memoria en palabras de doble precisión. En máquinas modernas se usa **8** o 16 para optimizar el acceso de la CPU a los datos.



## Analisis de parametros.


Los cálculos de **Eficiencia** están basados en el **$R_{peak}$ teórico de 179.2 GFLOPS** calculados para el  **AMD Opteron 6320** (operando a su frecuencia máxima de 2.8 GHz).

- Biprocesador (2 Sockets)
- Cada CPU Opteron 6320 aporta 8 núcleos físicos
- Sumando un total de 16 núcleos
- Frec. clock = 2.8 GHz

$$
\begin{align}
R_{peak} &= \text{Nucleos totales} \times \text{frecuencia} \times \text{GFLOPS por ciclo} \\
&= 16 \times 2.8 \times 4 \\
&= 179.2 \text{ GFLOPS}
\end{align}
$$

> La memoria RAM disponible es de 60GB, por que se lo llevó al limite pidiendole en el peor caso 53.96GB

### Tabla de Rendimiento y Escalabilidad (HPL)

**Variando N.**

| Matriz ($N$) | Bloques (NB=232) | Tiempo (segundos) | Tiempo (minutos) | Rendimiento (GFLOPS) | Eficiencia Real |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **13,920** | 60 | 14.75 s | 0.25 min | 121.92 | **68.04%** |
| **41,760** | 180 | 339.52 s | 5.66 min | 143.01 | **79.80%** |
| **44,080** | 190 | 401.84 s | 6.70 min | 142.10 | **79.30%** |
| **46,400** | 200 | 462.00 s | 7.70 min | 144.16 | **80.45%** |
| **51,040** | 220 | 609.75 s | 10.16 min | 145.38 | **81.13%** |
| **58,000** | 250 | 892.36 s | 14.87 min | 145.77 | **81.35%** |
| **71,920** | 310 | 1,676.94 s | 27.95 min | 147.89 | **82.53%** |
| **79,808** | 344 | 2,288.02 s | 38.13 min | 148.12 | **82.66%** |
| **82,128** | 354 | 2,493.24 s | 41.55 min | 148.13 | **82.66%** |

![N vs Rendimiento](img/n_vs_rendimiento.png)



**Variando NB con N=82.128.**


| Bloque (NB) | Tiempo de Ejecución | Rendimiento Real (GFLOPS) | Eficiencia Real (vs. $R_{peak}$) |
| :---: | :---: | :---: | :---: |
| **40** | 2,610.81 s (43.51 min) | 141.46 | 78.94% |
| **50** | 2,613.92 s (43.56 min) | 141.29 | 78.84% |
| **80** | 2,517.80 s (41.96 min) | 146.68 | 81.85% |
| **100** | 2,497.83 s (41.63 min) | 147.85 | 82.51% |
| **125** | 2,521.60 s (42.02 min) | 146.46 | 81.73% |
| **145** |  3,069.62 s (51.16 min)| 120.31 | 67.14% |
| **200** | **2,473.91 s (41.23 min)** | **149.28** | **83.30%**|
| **232** | 2,482.68 s (41.37 min) | 148.76 | 83.01% |
| **250** | 2,520.78 s (42.01 min) | 146.51 | 81.76% |


![NB vs Rendimiento](img/nb_vs_rendimiento.png)
> Notar que con los **NB** impares  el rendimiento cae notoriamente!




**Rendimiento por Geometría de Malla N = 82,128, NB = 145 para el peor caso**

| Malla ($P \times Q$) | Tiempo de Ejecución | Rendimiento (GFLOPS) | Eficiencia Real (vs. $R_{peak}$) | Impacto Relativo |
| :---: | :---: | :---: | :---: | :---: |
| **$4 \times 4$** (Cuadrada) | 2,518.87 s (41.98 min) | 146.62 | 81.82% | *Línea Base* |
| **$2 \times 8$** (Horizontal) | **2,514.80 s (41.91 min)** | **146.86** | **81.95%** | **+0.24 Gflops** |
| **$1 \times 16$** (Unidimensional) | 2,617.54 s (43.62 s) | 141.09 | 78.73% | **-5.53 Gflops** |

---



**Comparación Cruzada: Granularidad vs. Geometría ($N = 82,128$)**

| Malla ($P \times Q$) | Rendimiento con $NB = 145$ (Desalineado) | Rendimiento con $NB = 200$ (Óptimo) | Diferencia Neta | Eficiencia con $NB=200$ |
| :---: | :---: | :---: | :---: | :---: |
| **$4 \times 4$** (Cuadrada) | 146.62 GFLOPS | **149.20 GFLOPS** | **+2.58 GFLOPS** | **83.26%** |
| **$2 \times 8$** (Horizontal) | **146.86 GFLOPS** | 148.79 GFLOPS | **+1.93 GFLOPS** | **83.03%** |
| **$1 \times 16$** (Línea) | 141.09 GFLOPS | 142.42 GFLOPS | **+1.33 GFLOPS** | **79.48%** |


---



### Variando algoritmos de Broadcast (N = 82.128, NB=200, Q=P=4)


| Algoritmo en HPL.dat | Identificador HPL | Tiempo de Ejecución | Rendimiento (GFLOPS) | Eficiencia Real |
| :---: | :---: | :---: | :---: | :---: |
| **1ringM** (Anillo Modificado) | **WR11R2R4** | **2,502.92 s (41.72 min)** | **147.55** | **82.34%** |
| **2ring** (Doble Anillo) | WR12R2R4 | 2,505.16 s (41.75 min) | 147.42 | 82.27% |
| **1ring** (Anillo Clásico) | WR10R2R4 | 2,511.58 s (41.86 min) | 147.04 | 82.05% |

ref: https://www.netlib.org/benchmark/hpl/algorithm.html

> 1ringM y 2ring son los competidores directos en topología de anillo, se supone que 2ring mejoraria mas si la grilla se vuelve mas grande (aqui solo usamos Q=4)


---

### Competencia

Se realizaron compilaciones adicionales

- mkl fue la mejor opccion
- mkl para avx2 anduvo mejor debido a las ineficiencias de avx512, se compilo usando el flag -xSKYLAC=256 o algo asi ~
- Se optimizó MPI, sacando el limite que habia para uso de la placa infiniband sin limite
- Flags adicionales para
