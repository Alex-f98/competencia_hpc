
# HPC Base

- **Requisitos previos:**
  - Tener instalado `virt-install` y `cloud-utils`:
    ```bash
    sudo apt-get install virt-install cloud-utils
    ```

## 1. Configurar la Red Virtual de Gestión
Como se introdujo en el archivo README.md, el primer paso para armar un HPC es configurar la red virtual de gestión.
para ello se va a hacer todo manualmente, sin necesidad de scripts (por el momento) por lo que nos vamos a valer del archivo de `configs` y el de `images` solamente.

Bien, para crear una red en virsh manager se puede acceder por la GUI mediante `virt-manager` pero en mi caso me gusta crearlo por línea de comandos mediante `virsh`.

[Para crear una red virtual](https://devtechs.readthedocs.io/en/latest/topics/virtualization/network-virtualization/virtual-networks-libvirt.html#usando-virsh) se usa el comando `virsh net-define` seguido del nombre del archivo xml que define la red.

el archivo xml debe tener la siguiente estructura:

```xml
<network>
  <name>nombre_de_la_red</name>
  <bridge name='nombre_del_bridge'/>
  <ip address='direccion_ip' netmask='mascara_de_red'/>
</network>
```
Esta debe ser guardada en un archivo con extension `.xml` (en `/configs`) y luego se puede usar el comando `virsh net-define` para crear la red.

```bash
virsh net-define /path/to/network.xml
```

En mi caso:

Genero una red aislada, sin acceso a internet, con direccionamiento estatico (para acceder al sw de ser neceario y lo necesita para configurar el switch).

> En realidad los nodos deberian tener acceso a internet, lo vamos a configurar mucho mas adelante.

> Utilizo la red 192.168.20.0/24 porque las .10.0 ya la tenía en uso, se puede usar cualquiera.

```bash
# cd /config
<network>
    <name>hpc-mgmt</name>                                       # Nombre de la red
    <bridge name='virbr20'/>                                    # Nombre del bridge (puede ser cualquiera)
    <ip address='192.168.20.253' netmask='255.255.255.0'/>      # IP y mascara de red
</network>

virsh net-define hpc-mgmt_network.xml
virsh net-start hpc-mgmt 
virsh net-autostart hpc-mgmt
```

## 2. Crear el "Nodo Maestro" (Tu base de operaciones)


- **Descarga una imagen de debian 13 :**
  - https://cloud.debian.org/images/cloud/trixie/latest/
  - Se puede elegir entre diferentes formatos `*-amd64.qcow2`, por ejemplo: `debian-13-generic-amd64.qcow2` la cual fue seleccionada para este caso.
  > Se puede descargar con wget: `wget -O debian-13-base.qcow2 https://cloud.debian.org/images/cloud/trixie/latest/debian-13-generic-amd64.qcow2`
  
  > La misma será utilizada como plantilla para crear las máquinas virtuales.
  > También se puede virtualizar por encima de la imagen original sin necesidad de copiarla siempre (queda para más adelante)





- **Crear la máquina virtual en virt-manager:**
  - Puedes crearla directamente de la interfaz, pero pueden surgir errores y problemas con el usuario.
  - También existen archivos de configuración para automatizar el proceso pero en este punto es mejor solo usar el de meta-data.yml .
  - instalamos:
    ```bash
    sudo apt update && sudo apt install libguestfs-tools -y
    ```

  - Creamos el archivo `meta-data.yml` que contiene la información del metadata service, como el hostname, la IP, etc.
    ```bash
        instance-id: hpc-login-node-01
        local-hostname: hpc-login-node
        network:
          config: disabled
    ```

  - **Comando para crear la máquina virtual:**
    Vamos a usar virt-sysprep (o virt-customize). 
    Esta herramienta abre el archivo .qcow2 desde afuera y le escribe el usuario de forma nativa en el sistema de archivos de Debian
    (Esto lo hacemos porque se complica la configuración de los archivos necesarios, por algún bug no funciona bien con cloud-init)

    - Primero copiamos la imagen base:
      ```bash
      #cd /images
      cp debian-13-base.qcow2 debian-13-master.qcow2
      ```
    - Luego creamos un usuario y contraseña modificando directamente la imagen copiada.

    ```bash
    virt-customize -a debian-13-master.qcow2 \
        --run-command 'useradd -m -s /bin/bash -g sudo brian' \
        --password brian:password:brian \
        --run-command 'echo "brian ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers'
    ```
    > Este comando: crea al usuario brian, le asigna su carpeta de inicio, le mete la contraseña limpia en texto plano convirtiéndola en hash por dentro, y le da permisos de administrador sudo sin contraseña

    Luego debes crear la máquina:
    ```bash
    virt-install \
        --name login-node \
        --memory 2048 \
        --vcpus 2 \
        --disk path=debian-13-master.qcow2,device=disk \
        --cloud-init meta-data=../configs/master/meta-data.yml \
        --os-variant debian13
    ```

    - En este paso solo tenemos acceso a la consola de la máquina virtual (virsh console login-node) la conexión ssh será configurada después.
    - La máquina virtual se creará con el nombre `login-node` y seguramente por default se haya conectado a la red `default` (NAT) y no a la red `hpc-mgmt` que creamos anteriormente.
    - Agregamos la interfaz de red para la red `hpc-mgmt` a la maquina virtual:
        ```bash
        virsh destroy login-node
        virsh attach-interface --domain login-node --type network --source hpc-mgmt --model virtio --config
        virsh start login-node
        ```

      > En este paso para conectarme al nodo lo hago a traves de `virsh console login-node` pero si quieres conectarte por ssh necesitas configurar la la auntenticación
      > para ello hay que hacerlo manualmente dentro de la máquina virtual.
      > Una forma muy cabeza es:
      > ```bash
      > virsh console login-node
      > # luego hay que modificar el archivo de configuración de ssh
      > sudo nano /etc/ssh/sshd_config
      > # Cambia la configuración de autenticación para permitir password
      > PasswordAuthentication yes  #deberia estar en 'no' por defecto, esto se podrá solucionar con las configuraciones de cloud-init
      > 
      > # reinicia el servicio
      > sudo systemctl restart sshd
      > 
      > # ahora puedes conectarte por ssh
      > ssh brian@<ip_address>    #puedes ver la ip desde fuera de la vm con `virsh domifaddr login-node` o desde dentro de la vm con `ip -br a`
      > # para salir de la consola
      > exit
      > ```

    > La otra forma mas elegante es la siguiente:

    - Ahora hay que conectar la máquina a la red `hpc-mgmt`, para ello se podría usar Netplan pero por generalidad mejor usemos `systemd-networkd`:
    - habilitamos DHCP en la interfaz de red:
    ```bash
      #antes verifica el nombre de las interfaces con
      ip -br a
      #creemos el archivo
      sudo nano /etc/systemd/network/20-dhcp.network

      #pegamos lo siguiente
      [Match]
      Name=enp1s0  #esto puede cambiar

      [Network]
      DHCP=yes
    ```
    - Configurar la targeta del clúster
    ```bash
      sudo nano /etc/systemd/network/10-static.network
      #pega lo siguiente (en mi caso enp7s0 es la interfaz de la red hpc-mgmt(192.168.20.0/24))
      [Match]
      Name=enp7s0

      [Network]
      Address=192.168.20.1/24
    ```
    - Reiniciamos el servicio de networkd:
    ```bash
      sudo systemctl restart systemd-networkd
    ```
    - Verificamos que la configuración se aplicó correctamente:
    ```bash
      ip -br a
      ping www.google.com
      ping 8.8.8.8
    ```
    - Actualizamos el sistema y descargamos herramientas base
    ```bash
    sudo apt update && sudo apt upgrade -y
    ```
    > Nota: tambien se puede hacer todo esto con netplan, de echoi con el cloud init se genero aumeticamente una mini confg de netplan que se puede ver en `/etc/netplan/`
    ```bash
    ## Crear uno para hacer lo mismo que `10-static.network`
    sudo nano /etc/netplan/02-hpc.yaml

    network:
      version: 2
      ethernets:
        enp7s0:
          addresses:
            - 192.168.20.1/24
    ## las config netplan pueden convivir pero puede haber cosas raras si mas de una modifica una interfaz, podria configurar enp1s0  y la enp7s0 juntos, pero enp1s0 ya se configuro por defecto con cloud init

    ## aplicar los cambios
    sudo netplan apply
    ```
    > Nota: tmux es para sesiones de terminal persistentes, htop para monitoreo, gdisk para particionar, nfs-common para NFS, curl para descargar archivos, vim para editar archivos

    - Mapear los nombres de los nodos
    Para no tener que estar recordando los nombres de las ips configuradas, mapeamos los nombres de los nodos en el archivo `/etc/hosts`:
    ```bash
      sudo nano /etc/hosts
      
      192.168.20.1    master hpc-login-node
      192.168.20.11   nodo01
      192.168.20.12   nodo02
      192.168.20.13   nodo03
    ```
    > Nota: estas son las IPs que configuramos en la interfaz de red de cada máquina virtual, puedes usar cualquier rango de IPs que no esté en uso en tu red.

    - MOMENTO!, y claro faltan los nodos! así que podemos crearlos de la misma forma que creamos el login-node, pero esta vez sin la interfaz de red NAT.
    ### Crear el Nodo 01
    ```bash
    # 1. Copia tu disco base limpio para el Nodo 01
    cp debian-13-base.qcow2 debian-13-nodo01.qcow2

    # 2. Inyecta el usuario 'brian' con la misma contraseña en el disco antes de encenderlo
    virt-customize -a debian-13-nodo01.qcow2 \
        --run-command 'useradd -m -s /bin/bash -g sudo brian' \
        --password brian:password:competenciahpc \                                 #notar que cambie la contraseña
        --run-command 'echo "brian ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers'

    # 3 crea un nuevo archivo de metadatos en `configs/nodos/meta-data-nodo01.yml`
            instance-id: i-compute-node-01
            local-hostname: nodo01

    # 4. Lanza la instalación conectada SOLO a la red del clúster
    virt-install \
        --name nodo01 \
        --memory 2048 \
        --vcpus 2 \
        --disk path=debian-13-nodo01.qcow2,device=disk \
        --network network=hpc-mgmt,model=virtio \
        --cloud-init meta-data=../configs/nodos/meta-data-nodo01.yml \
        --os-variant debian13
    ```

    - **Nuevamente repetir el paso de configurar la ip estatica!**
    ```bash
      sudo nano /etc/systemd/network/05-static.network
    ```
    ```bash
      [Match]
      Name=enp1s0

      [Network]
      Address=192.168.20.11/24
    ```
    - Reiniciamos el servicio de networkd:
    ```bash
      sudo systemctl restart systemd-networkd
    ```
    - Verificamos que la configuración se aplicó correctamente:
    ```bash
      ip -br a
      ping www.google.com
      ping 8.8.8.8
    ```
    > Nota: si no aparece la interfaz con ip asignada posiblemente sea por que netplan lo está sobreescribiendo, en ese caso puedes deshabilitarlo con:
    ```bash
      sudo systemctl disable netplan
      sudo systemctl stop netplan
    ```
    o simplemente cambiar el nombre del archivo crear a un número menor (04-static.network en lugar de 05-static.network este número es una prioridad de ejecución)

    - Volvemos a poner los diccionarios para que conozcan los nodos y el master:
        ```bash
        sudo nano /etc/hosts
        
        192.168.20.1    master hpc-login-node
        192.168.20.11   nodo01
        192.168.20.12   nodo02
        192.168.20.13   nodo03
        ```
    - **repetir proceso para otros nodos**
 
 ## Generar conexiones ssh de nodo Login(master) a los nodos

 - Primero se debe habilitar la conexión ssh en los nodos (en el nodo01):
    ```bash
      #verifica si `PasswordAuthentication yes` 
      sudo cat /etc/ssh/sshd_config
      # si esta marcado como no, edita el archivo
      sudo nano /etc/ssh/sshd_config
      # reinicia el servicio ssh
      sudo systemctl restart ssh
    ```
 - Prueba conexión ssh con contraseña desde el master al nodo01
    ```bash
      ssh brian@nodo01
      #te debería pedir la contraseña del nodo01, deberías poder ingresar sin problemas.
    ```

 - Desde el nodo master vamos a crear una llave ssh para que pueda conectarse a los nodos
    ```bash
      ssh-keygen -t rsa -b 4096
      #dale enter a todo (en estos momentos no quiero generar algo especifico)
    ```

    - Copiar la llave pública al nodo01 (si anduvieron los pasos anteriores)
    ```bash
      ssh-copy-id brian@nodo01
      # este último paso se debe repetir para todos los demás nodos!
    ```
    - En este punto deberías poder acceder al nodo01 desde el master sin necesidad de contraseña:
    ```bash
      ssh brian@nodo01
      #o
      ssh nodo01
    ```

 

## Configurar almacenamiento compartido (Network File System - NFS)

NFS (Network File System) es un protocolo de red que permite que los archivos se compartan entre múltiples sistemas operativos. En un clúster HPC, NFS se utiliza para compartir archivos entre los nodos del clúster, lo que permite que los trabajos se ejecuten en cualquier nodo del clúster y accedan a los mismos archivos.

ej: Si tengo `/home/brian` en el master, y quiero que los nodos puedan acceder a ese directorio, puedo montarlo en todos los nodos como `/home/brian`
> Nota: En este caso usaremos `/opt/ohpc_shared` como directorio compartido pero debería ser otro servidor por fuera del login (para más adelante)

- Crear grupo, en estos momentos solo hay un grupo `sudo`, vamos a crear el grupo `admins` 
  ```bash
      #chequea
      sudo group
      #crea el grupo
      sudo groupadd admins
      #agrega al usuario brian al grupo admins
      sudo usermod -aG admins brian
      #Luego cerramos sesión y volvemos a entrar para que se aplique el cambio

  ```

- En el modo login (master):
  ```bash
     sudo mkdir -p /opt/ohpc_shared

     #Para que usuario brian y nodos puedan escribir
     sudo chown -R brian:admins /opt/ohpc_shared
     sudo chmod 777 /opt/ohpc_shared

     #Luego instalo el servidor NFS
     sudo apt update && sudo apt install -y nfs-kernel-server

     # Ahora hay que decirle a NFS "qué carpeta compartir y con quién". Editá el archivo de exportaciones
     sudo nano /etc/exports
     # al final del archivo
     /opt/ohpc_shared  192.168.20.0/24(rw,sync,no_subtree_check,no_root_squash)
     # Esa línea en /etc/exports define qué carpeta se comparte por red y con qué permisos.
     # - rw: permiso de lectura y escritura
     # - sync: sincronización de escritura
     # - no_subtree_check: deshabilita la verificación de subárboles
     # - no_root_squash: permite que el usuario root del cliente tenga los mismos privilegios que el usuario root del servidor

     # Activa las exportaciones y reinicia el servicio
     sudo exportfs -arv
     sudo systemctl restart nfs-kernel-server
  ```
- En los nodos:
 Es necesario descargar paquetes como por ejemplo: `sudo apt update && sudo apt install -y nfs-common` pero los nodos no tienen acceso a internet, por lo que necesitamos copiar los paquetes del master a los nodos.

  - Realizamos la instalación en nodo01 **desde el master**:
  ```bash
      #Bajar el instalador del paquete sin instalarlo.
      mkdir -p ~/paquetes && cd ~/paquetes
      sudo apt update
      apt-get download nfs-common libnfsidmap1 rpcbind libevent-core-2.1-7t64 keyutils # deberia descargar muchos archivos *.deb
      # -nfs-common: cliente NFS
      # -libnfsidmap1: librería para mapeo de IDs (hace que "briaqn" en un nodo sea "brian" en otro)
      # -rpcbind: servicio RPC (NFS usa RPC para comunicarse)
      # -libevent-core-2.1-7t64: librería para eventos (lo necesita RPC/NFS)
      # -keyutils: herramientas para gestionar claves (lo necesita NFS para autenticación)

      #Copiar los paquetes al nodo01
      scp *.deb brian@nodo01:~/paquetes/
      #o
      scp *.deb nodo01:~/paquetes/


      #Volver a la terminal nodo01 y instalar los paquetes
      # Esto ya conviene hacerlo desde una conexión ssh al nodo01(desde el nodo login ~ para más placer)
      cd ~/paquetes
      sudo dpkg -i *.deb
  ```
- Bien, desde el nodo master nos mantenemos conectados al nodo01
  ```bash
      #ssh nodo01

      #Creamos el directorio compartido(espejo del master)
      sudo mkdir -p /opt/ohpc_shared
      
      #Damos permisos de escritura
      sudo chmod 777 /opt/ohpc_shared
      
      #Montamos el directorio compartido
      #mount -t nfs <ip_master>:<path_shared> <ruta_local>
      sudo mount -t nfs master:/opt/ohpc_shared /opt/ohpc_shared 

      # /etc/fstab para que se monte automaticamente al reiniciar
      #echo "master:/opt/ohpc_shared /opt/ohpc_shared nfs defaults 0 0" | sudo tee -a /etc/fstab
      # mount -a # montar todo los que sepas montar
      #mejor montar todo el home
      #echo "master:/home /home nfs defaults 0 0" | sudo tee -a /etc/fstab
      # mount -a

      #Probamos que el montaje funciona, creamos un archivo desde nodo01
      echo "Hola mundo prueba OK????" > /opt/ohpc_shared/cluster_test.txt
      #salimos del nodo01
      exit
      #miramos si estamos en master
      cat /opt/ohpc_shared/cluster_test.txt
      #si todo ok, podemos continuar
  ```
  - Repetir el proceso para nodo02 ... nodo0n

## Instalar MPI (Message Passing Interface)

MPI es una interfaz de programación que permite la comunicación entre procesos en un clúster de computadoras. 
Es esencial para la ejecución de aplicaciones paralelas en un HPC.
Los archivos que se lancen dentro de ohpc_shared serán los que se ejecuten en el cluster en paralelo gracias a MPI.

- En el modo login (master):
  ```bash
      #Instalar MPI
      sudo apt update
      sudo apt install -y openmpi-bin openmpi-common libopenmpi-dev
  ```
  Bien, resulta que OpenMPI tiene muchas dependencias, porque es mejor crear un archivo que contenga todos los paquetes necesarios para la instalación.

  ```bash
      #Crear archivo con todos los paquetes necesarios
      cd paquetes
      mkdir mpi
      cd mpi

      #Este truquito barato va a ser difícil recordar....
      apt-get --simulate install openmpi-bin openmpi-common libopenmpi-dev | grep '^Inst' | awk '{print $2}' > lista.txt

      #En esa misma carpeta descargar las dependencias
      cat lista.txt | xargs apt-get download

      cd ..
      #Enviamos la carpeta completa con todos los paquetes
      scp -r mpi nodo01:/home/brian/paquetes/
  ```
  - Desde el nodo login accedemos al nodo01
  ```bash
      ssh nodo01
      cd ~/paquetes/mpi
      #Instalamos todos los paquetes
      sudo dpkg -i *.deb
  ```

  - En este punto ya deberíamos tener MPI instalado en el nodo01
  - Repetir el proceso para nodo02 ... nodo0n
  - Probemos si funciono! vamos a login y corramos algo.
  > Nota: Probablemente falte un archivo, en ese caso, descargarlo y repetir el proceso.
  > cd ~/paquetes/mpi
  > apt-get download libnl-3-200 libnl-route-3-200
  > scp libnl*.deb brian@nodo01:~/paquetes_mpi/
  > #entrando al nodo01
  > cd ~/paquetes_mpi
  > sudo dpkg -i libnl*.deb

  ```bash
      nano hola_mpi.c
      ----
      #include <mpi.h>
      #include <stdio.h>

      int main(int argc, char** argv) {
          MPI_Init(NULL, NULL);

          int mpi_rank;
          MPI_Comm_rank(MPI_COMM_WORLD, &mpi_rank);

          int cluster_size;
          MPI_Comm_size(MPI_COMM_WORLD, &cluster_size);

          char processor_name[MPI_MAX_PROCESSOR_NAME];
          int name_len;
          MPI_Get_processor_name(processor_name, &name_len);

          printf("Hola Mundo desde el proceso %d de un total de %d en la maquina: %s\n", 
                mpi_rank, cluster_size, processor_name);

          MPI_Finalize();
          return 0;
      }
      ----
      #compilamos
      mpicc hola_mpi.c -o hola_mpi
      #ejecutamos
      mpirun -np 1 -H localhost,nodo01 /opt/ohpc_shared/hola_mpi
      #> Hola Mundo desde el proceso 0 de un total de 1 en la maquina: hpc-login-node
  ```
  - Instalemos lo mismo para el nodo02 y probemos de vuelta.
  ```bash
      mpirun -np 3 -H localhost,nodo01,nodo02 /opt/ohpc_shared/hola_mpi   #si pongo más de 3 me llora.
      #> Hola Mundo desde el proceso 0 de un total de 3 en la maquina: hpc-login-node
      #> Hola Mundo desde el proceso 1 de un total de 3 en la maquina: nodo01
      #> Hola Mundo desde el proceso 2 de un total de 3 en la maquina: nodo02
  ```

  - También, como no está configurado el SLURM MPI no sabe cuántos núcleos tenemos disponibles por máquina, por defecto asume que es solo 1.
    para configurarlo hacer lo siguiente.
    ```bash
    echo locahost slots=2 >> hostfile
    echo nodo01 slots=2 >> hostfile
    echo nodo02 slots=2 >> hostfile

    # Ahora sí, ejecutamos con 6 debido a que tengo 2 núcleos por máquina
    mpirun -np 6 --hostfile hostfile /opt/ohpc_shared/hola_mpi
    ```

## Administrar todos los nodos a la vez

- Se puede hacer un for para instalar en todos los nodos, ejecución secuencial
```bash
for nodo in nodo01 nodo02; 
do 
    echo "=== $nodo ==="; 
    ssh brian@$nodo "uptime"; 
done
#Reemplazar "uptime" por el comando que quieras ejecutar
```
- También usar pdsh (Parallel Distributed Shell) el cual ejecuta en paralelo
```bash
sudo apt update && sudo apt install -y pdsh
pdsh -w nodo01,nodo02 "free -m"
# 0 
pdsh -w nodo0[1-2] "free -m"
```



  
