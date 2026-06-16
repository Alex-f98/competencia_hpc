# Competencia 2da semana

> **El archivo de instalación se encuentra en 02_hpc_slurm_instalacion.md**

## Probemos slurm.

- Primero probemos si encuentra los nodos:
```bash
sinfo
#debería dar el estado en idle
```

```bash
srun -N 2 hostname
#debería dar el hostname de los dos nodos
# nodo01
# nodo02
# ...
```

vamos a crear un archivo para correrlo con slurm.

- creamos un archivo llamado `test_slurm.sh` con el siguiente contenido:
```bash
#!/bin/bash
#SBATCH --job-name=mi_primer_test
#SBATCH --nodes=2
#SBATCH --tasks-per-node=1
#SBATCH --output=resultado_%j.log

echo "Arrancando el trabajo en el cluster a las: $(date)"
echo "Mi ID de trabajo es: $SLURM_JOB_ID"

# Cada nodo va a decir quién es y va a dormir 10 segundos
srun hostname
sleep 10

echo "Trabajo terminado a las: $(date)"
```

> Si por algún motivo no corre bien el script seguramente es por que nos falto instalar srun y demas
> `pdsh -w nodo0[1-2] "which srun || ls /usr/bin/srun /usr/sbin/srun /usr/local/bin/srun`

> `pdsh -w nodo0[1-2] "sudo apt-get update && sudo apt-get install -y slurm-client"`

Deberías ver un resultado así
```bash
#corre lo siguiente
sbatch test_slurm.sh

#verifica la salida
cat resultado_*.log

Arrancando el trabajo en el cluster a las: Mon Jun  1 20:31:20 UTC 2026
Mi ID de trabajo es: 4
nodo01
nodo02

```

## Test HPL

> Este debe ser instalado en cada usuario que lo quiera usar, en mi caso lo instalé en un usuario cualquiera y funcionó bien.

Instalamos desde el repositorio el test HPL, para ello empezamos descargando sus dependencias

1 - Instalación de paquetes y dependencias
```bash
pdsh -w nodo0[1-2],hpc-login-node "sudo apt-get update && sudo apt-get install -y build-essential gfortran mpi-default-dev libopenblas-dev automake autoconf libtool"
```

2 -  Descargamos el paquete HPL desde github.
```bash
cd ~
git clone https://github.com/icl-utk-edu/hpl.git #apt install git   (si no fue instalado)
cd hpl
```
3 - Configuramos el paquete
```bash
./configure CPPFLAGS="-DHPL_CALL_CBLAS" LDFLAGS="-L/usr/lib/x86_64-linux-gnu" LIBS="-lopenblas"
```

4 - Compilamos el paquete
```bash
make
```

5 - Verificamos que se haya compilado correctamente
```bash
ls -lh bin/xhpl
```

6 - configuración de la matriz matematica (HPL.dat)

Creamos un archivo de configuración para un testeo inicial súper liviano, definiendo una matriz pequeña de $1000 \times 1000$ elementos (Ns=1000).

Para aprovechar los 2 nodos con sus 2 CPUs cada uno (4 cores en total), configuramos la grilla lógica de procesos de HPL en un esquema bidimensional de $2 \times 2$ (Ps=2 y Qs=2), logrando que el producto de la grilla ($2 \times 2 = 4$) coincida exactamente con las tareas que va a lanzar el planificador.



7- Orquestación e inyección en SLurm (run_hpl.sh)

Se diseña un script de entrega (sbatch) configurado específicamente para la topología de tu hardware:

-  reservan los 2 nodos físicos.
-  solicitan 4 tareas (ntasks) en total.
-  Se asignan 2 tareas por nodo (mapeando directo a tus 2 CPUs por máquina).
-  Se añaden el flag --mpi=pmix para garantizar que la comunicación interna de OpenMPI se sincronice perfectamente a través de los demonios de Slurm entre los nodos.

```bash
cat run_hpl.sh 

    #!/bin/bash
    #SBATCH --job-name=HPL_Git
    #SBATCH --nodes=2
    #SBATCH --ntasks=2
    #SBATCH --tasks-per-node=1
    #SBATCH --output=resultado_hpl_%j.log

    # Ruta al NFS
    cd /home/brian/hpl/testing

    echo "Lanzando HPL en el cluster..."
    srun ./xhpl

#Corremos
sbatch run_hpl.sh
```