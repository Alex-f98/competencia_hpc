# Competencia HPC - Semana 2


## **Instalación de NIS**

NIS (Network Information Service) es un servicio que permite compartir información de usuarios, grupos y otros datos de sistema entre múltiples máquinas en una red.

```bash
[ NODO MAESTRO (Servidor NIS) ]
          IP: 192.168.20.1 (master)
          Base de Datos Local: /etc/passwd, /etc/group
                    │
                    ▼  Compila mapas con: ypinit -m
          [ Tablas NIS compiladas ] (Ej: passwd.byname)
                    │
       ┌────────────┴────────────┐  Envía datos por red (RPC)
       ▼                         ▼
 [ NODO 01 (Cliente) ]     [ NODO 02 (Cliente) ]
   IP: 192.168.20.11         IP: 192.168.20.12
   Corre: ypbind             Corre: ypbind
```

- Instalación (Nodo maestro):
```bash
# Instalar paquetes NIS
sudo apt update && sudo apt install -y nis rpcbind
```

- Setear dominio permanente
```bash
echo "ohpc.local" | sudo tee /etc/defaultdomain
sudo sysctl kernel.domainname=ohpc.local
```
- Configurar servidor para que se escuche a si mismo
```bash
# en /etc/yp.conf
domain ohpc.local server localhost
```

- Para evitar que cualquiera vea las contraseñas agregar la red privada y comentar la línea que dice "broadcast"
```bash
# en /etc/ypserv.securenets
# broadcast
255.255.255.0     192.168.20.0
```

- Iniciar base de datos
```bash
sudo /usr/lib/yp/ypinit -m #ya aparece master ahi, presionar enter , CTRL+D y -y
```

- Iniciar servicios
```bash
# 1. Los dejas configurados para que arranquen solos si se reinicia el Maestro
sudo systemctl enable rpcbind ypserv yppasswdd

# 2. Los encendés en este preciso momento
sudo systemctl start rpcbind ypserv yppasswdd
```

- **Instalación en los nodos**

> Esto es MUCHO mas facil dando acceso a internet a los nodos, pero se configura mas adelante, tambien se va a usar PXE mas adelante.

Lamentablemente vamos a tener que descargarnos los instaladores del nis y rpcbind manualmente para poder pasarselos a los nodos.

Lo buenos es que vamos a hacer uso de los comandos para correr en todos los nodos a la vez

```bash
# Descargar los paquetes en el maestro
mkdir -p ~/paquetes/nis_cliente && cd ~/paquetes/nis_cliente
sudo apt update

apt-get download nis yp-tools ypbind-mt rpcbind libnsl2 ypserv make libnss-nis nscd
#nis: es el servicio principal del NIS
#yp-tools: herramientas para gestionar los mapas NIS
#ypbind-mt: cliente NIS que permite a los clientes acceder a los mapas NIS
#rpcbind: daemon que gestiona las llamadas a procedimientos remotos (RPC)
#ypserv: daemon que gestiona las llamadas a procedimientos remotos (RPC)
#make: herramienta para compilar programas
#libnss-nis: biblioteca para integrar NIS con el sistema de nombres
#nscd: daemon que gestiona las llamadas a procedimientos remotos (RPC)
```


```bash
pdsh -w nodo0[1-2] "mkdir -p ~/paquetes/nis_cliente"
#pdcp -w nodo0[1-2] *.deb /home/brian/paquetes/nis_cliente/  # NI P$%& IDEA DE COMO HACERLO, CREO QUE NO ANDA PARA ESTOS CASOS, solo ejecucion
#scp para cada nodo
scp ~/paquetes/nis_cliente/*.deb nodo01:~/paquetes/nis_cliente/
scp ~/paquetes/nis_cliente/*.deb nodo02:~/paquetes/nis_cliente/

pdsh -w nodo0[1-2] "sudo dpkg -i ~/paquetes/nis_cliente/*.deb"
```

- Configurar el **cliente** NIS del nodo
```bash
echo "ohpc.local" | sudo tee /etc/defaultdomain
sudo sysctl kernel.domainname=ohpc.local
```

- Configurar la ip del maestro
```bash
sudo nano /etc/yp.conf

domain ohpc.local server 192.168.20.1
```
- Agregar NIS al SW de identidades
```bash
sudo nano /etc/nsswitch.conf # vas a tener esas lineas pero solo con files, agrega nis y fue.
passwd:         files nis
group:          files nis
shadow:         files nis
```

- Frenar el servidor y prender el cliente

```bash
# Apagamos el servidor en el nodo para que no moleste
sudo systemctl stop ypserv yppasswdd
sudo systemctl disable ypserv yppasswdd

# Encendemos y dejamos fijo el cliente NIS
sudo systemctl enable rpcbind ypbind
sudo systemctl restart rpcbind ypbind
sudo systemctl restart ypbind # por si no arrancó vaya a saber por qué.

ypcat passwd
```

- Configurar la carpeta /home del usuario

- crear un usuario
```bash
sudo adduser dummy-user-hpc-01 #le puse contraseña "user"

#Actualizamos el mapa NIS
sudo make -C /var/yp
sudo yppush  #este no hace falta
```

```bash
# Una posible solución es modificar directamente el archivo en 
# sudo vim /etc/pam.d/common-session
# como se sugiere en la guia: https://jackyko1991.github.io/journal/Cluster-Setup-2.html
# esto hace lo mismo pero no si se actualiza Debian esto se puede sobrescribir asi que se sugiere:

sudo pam-auth-update --enable mkhomedir
```
Bien, con esto si creo un nuevo usuario el sistema creará automáticamente en /home/username.

- Chequear si los nodos ven el usuario en simultaneo (desde el maestro)
```bash
pdsh -w nodo0[1-2] "getent passwd dummy-user-hpc-01" #tambien puede acceder a cada nodo y correr el comando
```
Hasta aquí deberíamos poder tener un usuario que pueda ingresar a login pero ya con su carpeta en /home.

podemos ponernos en el papel de usuario e ingresar por ssh como lo haríamos en un cluster.
```bash
ssh dummy-user-hpc-01@<ip_del_nodo_login> 
#si no la sabes tu ip puedes poner en el nodo login: ip -br a
# va a ser la ip que alcances desde tu pc fisica.
```

- **Creamos /home compartidos**

```bash
# Modificamos el archivo de exportaciones de NFS
sudo nano /etc/exports

#Reemplazamos la linea que antes exportaba /opt/shared... por esta:
/home    192.168.20.0/24(rw,sync,no_subtree_check,no_root_squash) #podes reemplazar la ip por master en nuestro caso
#rw: permite leer y escribir
#sync: sincroniza los cambios
#no_subtree_check: no verifica si el directorio esta en el root del export
#no_root_squash: no cambia el usuario root a nobody

#exportfs -ra: recarga las exportaciones
sudo exportfs -ra
``` 

Luego habrá que montar el /home en cada nodo.

pero ya teníamos un directorio montado de antes, bueno lo matamos, porque cuando montemos /home esta van a quedar ocultas... al pedo

```bash
pdsh -w nodo0[1-2] "sudo rm -rf /home/dummy-user-hpc-01" #para que sea mas limpio
``` 

Ahora si, vamos a configurar el montaje automatico, antes (01_hpc_base.md) se montaba una vez y con un reinicio se desconfiguraba, aqui será permanente y automatico.

- Modificar fstab 
```bash
# Para cada nodo hacer lo siguiente
sudo nano /etc/fstab

#agregar la siguiente linea al final
192.168.20.1:/home    /home    nfs    defaults,_netdev    0    0
# defaults: opciones por defecto
# _netdev: montar después de que la red esté disponible (sino se traba al arrancar)

#Montar automaticamente todo lo que se pueda montar
sudo mount -a
```

Comprobar

```bash
df -h | grep /home # tiene que mostrar que /home viene del master
ls -la /home # vas a ver los mismos archivos y usuarios que tenes en el maestro
```


- y con todo esto nos vamos cuenta que la configuración de ssh queda rota, arreglarlo.

 Acá hay algo interesante, si bien ahora compartimos /home las claves publicas dentro de .ssh estan ahí en todos los nodos! debería poder ingresar por ssh sin que me pidan ninguna contraseña.

 Bueno, cuando hacíamos el ssh_copy_id se copiaba la clave publica al archivo authorized_keys del usuario remoto, pero ahora como estamos compartiendo /home, la clave publica ya esta en todos los nodos.
 Asi que desde master(login_node) copiamos la clave publica en el archivo authorized_keys y automagicamente debería aparecer en todos los nodos, y listo tendríamos acceso ssh sin contraseña.

## **apt install en nodos**
 como me rompe las $%&/ tener que estar instalando dependencias de cada paquete en master y pasarselas a slurm (cuando apt install resuelve todo) voy a darle la posibilidad a cada nodo de poder hacer esto sin la necesidad momentáneamente de tener internet en master




 Excelente. Vamos a **borrar el quilombo anterior con método**, y dejar **apt‑cacher‑ng funcionando limpio**, sin arrastrar nada raro.  
Te doy **pasos exactos**, primero **reset**, después **proxy**.

***


-  CONFIGURAR `apt-cacher-ng`

Instalar apt‑cacher‑ng en el MASTER

```bash
sudo apt update
sudo apt install apt-cacher-ng
```
Verificá:
```bash
systemctl status apt-cacher-ng
```

- Verificar que escucha bien

Por defecto escucha en **3142**.

En el master:

```bash
curl http://localhost:3142
```


- Configurar los NODOS para usar el proxy

En **cada nodo**:

```bash
sudo nano /etc/apt/apt.conf.d/01proxy
#pegar el siguiente contenido
Acquire::http::Proxy "http://MASTER_IP:3142";

#o bien usar pdsh para hacerlo en todos los nodos a la vez
pdsh -w nodo0[1-2] "echo 'Acquire::http::Proxy \"http://MASTER_IP:3142\";' | sudo tee /etc/apt/apt.conf.d/01proxy"
```
Ejemplo:
```text
Acquire::http::Proxy "http://192.168.20.1:3142";
```
> Usá IP, no hostname, para evitar DNS raros.

-  En un nodo (nodo01)

```bash
sudo apt update
# o 
pdsh -w nodo0[1-2] "sudo apt update"
```

 Esto ahora debería funcionar SIN errores de dependencias aunque el nodo no tenga internet directo

```bash
sudo apt install slurmd
#APT:
# resuelve TODAS las dependencias
# descarga vía el master
# cachea todo en `/var/cache/apt-cacher-ng`

#o 
pdsh -w nodo0[1-2] "sudo apt install slurmd -y"
```

- Ver el cache crecer (en el master)

```bash
ls /var/cache/apt-cacher-ng
```

Vas a ver `.deb` acumulándose.

> Si quiero borrar este servicio simplemente borrar el archivo creado en los nodos con: `pdsh -w nodo0[1-2] "sudo rm /etc/apt/apt.conf.d/01proxy"`

> Opcional: `sudo apt purge apt-cacher-ng`

## Sincronizar tiempos entre master y nodos

SLURM necesita de una base de tiempo consistente entre master y nodos para funcionar correctamente.
pero nuestros nodos no tienen acceso a internet para sincronizar con servidores NTP y aunque mas adelante les vamos a dar acceso a internet, igualmente se tienen que poder sincronizar a través del
master, por ello se debe configurar lo siguiente.


- Instalar chrony en el master y los nodos

```bash
#En master
sudo apt install chrony -y

#En nodos
pdsh -w nodo0[1-2] "sudo apt install chrony -y"
```

- Configurar el servicio chrony en el master
```bash
sudo nano /etc/chrony/chrony.conf
#agregar lo siguiente:

  pool pool.ntp.org iburst
  #pull de servidores NTP publicos sincroniza al arrancar.

  makestep 1.0 3
  #permite corrección brusca al iniciar (desfase 1s 3act.)

  allow 192.168.20.0/24
  #permitir clientes dentro de LAN

  local stratum 10
  #mantiene el reloj coherente si se corta internet(mantengo servicio).
```

- Reiniciar el servicio en el master
```bash
sudo systemctl restart chrony
chronyc tracking
```

- Tambien configurar el servicio chrony en los nodos
```bash
#Configurar directamente en todos los nodos el archivo de configuración
pdsh -w nodo0[1-2] "echo 'server master iburst' | sudo tee -a /etc/chrony/chrony.conf"
pdsh -w nodo0[1-2] "echo 'makestep 1.0 3' | sudo tee -a /etc/chrony/chrony.conf"       #permite corrección brusca al iniciar (desfase 1s 3act.)

#correr el servicio en los nodos
pdsh -w nodo0[1-2] "sudo systemctl restart chrony"

#debe quedar asi:
  server master iburst
  makestep 1.0 3
```

- Verificar la sincronización en los nodos
```bash
chronyc tracking

# en master
timedatectl

# en nodos
pdsh -w nodo0[1-2] "timedatectl"

# deberian mostrar la misma hora
# el flag Synchronized debe estar en yes
```

- **Instalación de Slurm**

Hay que respetar la documentación para entornos profesionales, para esto que es mas de laboratorio voy a usar apt para instalar todo.
pero teniendo en cuenta lo que se dice en la documentación oficial https://slurm.schedmd.com/quickstart_admin.html

**MUNGE**: Slurm no arranca si no tenés MUNGE instalado y configurado con la misma clave binaria en todas las máquinas. Es el servicio que encripta los mensajes para que el Nodo sepa que la orden viene realmente del Maestro.

https://slurm.schedmd.com/quickstart_admin.html#rpmbuild

> La instalacion se encuentra en el `02_hpc_slurm_instalacion.md` y luego sigue como usarlo y un pequeño teste en `02_hpc_slurm-hpl.md`









## Referencias

- https://linuxvox.com/blog/nis-linux/

- https://www.dotlinux.net/linux-system-administration/configuring-ldap-on-linux-a-system-administrators-guide/

- https://slurm.schedmd.com/overview.html

- https://blog.devops.dev/slurm-complete-guide-a-to-z-concepts-setup-and-trouble-shooting-for-admins-8dc5034ed65b