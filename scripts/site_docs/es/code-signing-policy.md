# Política de firma de código

**Estado: el instalador aún no está firmado para Windows.** TT HostKit se está preparando para solicitar a la
SignPath Foundation la firma de código gratuita para proyectos de código abierto. Hasta que se acepte,
`TTHostKit-Setup.exe` no está firmado, Windows muestra su aviso "Windows protected your PC" y
cada versión publica sumas de verificación SHA-256 para poder comprobar una descarga.

**La copia de Microsoft Store está firmada.** Desde la versión 2.2.4, cada versión también crea un paquete para Microsoft Store (MSIX) a partir del mismo código fuente. La tienda firma ese paquete, así que una copia instalada desde la tienda se abre sin el aviso. El instalador de GitHub no ha cambiado y sigue sin firmar.

Además, desde la versión 2.2.0 la app comprueba sus propias actualizaciones: la lista de sumas de verificación de la versión
está firmada con una clave que pertenece a este proyecto, y la app rechaza una actualización cuya lista no esté
firmada con ella. Eso no es un certificado de firma de código de Windows y no quita el aviso.
Consulta [La clave de actualización propia del proyecto](#the-projects-own-update-key).

Cuando el proyecto sea aceptado, las versiones llevarán esta declaración:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

El certificado pertenece a la SignPath Foundation, así que Windows mostrará **SignPath Foundation**
como editor del instalador.

## What gets signed

Solo `TTHostKit-Setup.exe`, el instalador, creado a partir del código fuente de
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Contiene los archivos propios de este proyecto
y nada de nadie más; la lista completa está en los
[avisos de terceros](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## The project's own update key

`SHA256SUMS.txt`, la lista de sumas de verificación de los archivos de Windows de una versión, se firma en la compilación
con una clave Ed25519. La firma se publica a su lado como `SHA256SUMS.txt.sig`. La mitad privada
es un secreto del repositorio de GitHub, usado solo por la compilación; la mitad pública está en la app
(`tthostkit/update_key.py`). Antes de instalar una actualización, la app comprueba la firma de la
lista y luego la descarga contra la lista, y no instala nada si falla alguna de las dos.

Desde la versión 2.2.0 la lista de sumas de verificación de los archivos de Mac (`SHA256SUMS-mac-*.txt`) se firma
de la misma forma, con su firma a su lado. Nada comprueba esa firma por ti: está ahí para
quien quiera comprobar a mano una descarga de Mac.

Lo que esto no cubre: el instalador que una persona descarga a mano, las líneas de instalación de Windows y Mac
(solo comprueban la suma de verificación) y un clon de git. Tampoco puede proteger contra alguien que
se haya apoderado del propio repositorio.

## How a release is built

1. Se sube al repositorio una etiqueta de versión (por ejemplo `v2.0.4`).
2. GitHub Actions ejecuta [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   en un runner de Windows alojado por GitHub. No se compila nada en un ordenador personal.
3. La compilación comprime los archivos que git rastrea y compila el instalador. Luego instala el resultado
   en una carpeta temporal, ejecuta allí las pruebas de la app y lo desinstala.
4. Tras la aceptación, la misma ejecución enviará el instalador a SignPath. Cada solicitud de firma se
   aprueba a mano para cada versión, y SignPath comprueba que el archivo procede de esta compilación de
   este repositorio.
5. La misma ejecución adjunta el instalador, el zip, sus sumas de verificación SHA-256, la firma de
   esa lista y los scripts de instalación a un borrador de versión de GitHub para la etiqueta. El único paso que hace una persona es leer ese borrador y publicarlo;
   ningún archivo se descarga y se vuelve a subir a mano.

## Team roles

| Role | Who |
|---|---|
| Committers and reviewers | [Owners of the TTHostKit organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Approvers | [Owners of the TTHostKit organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

El proyecto tiene un solo responsable, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), que escribe
el código, revisa cada contribución de cualquier otra persona antes de integrarla y aprueba cada
solicitud de firma. Todos los que tienen acceso usan inicio de sesión con varios factores en GitHub y en SignPath.

## Privacy policy

TT HostKit no tiene cuenta ni servidor propio, y no envía telemetría, analíticas ni informes
de errores a nadie. Lo que guarda se queda en el PC del usuario.

Para hacer su trabajo se conecta a lo siguiente, y a nada más:

- **TikTok**, para comprobar las cuentas que añadió el usuario, reproducir y grabar lives y leer el chat del live.
- **Un servicio de firma (Euler Stream)** que usa la biblioteca de código abierto TikTokLive para abrir la
  conexión del chat del live. Recibe el nombre de usuario del live al que se conecta.
- **GitHub**, una vez al día por defecto, para ver si existe una versión más nueva; esto se puede desactivar
  en Settings → Updates. También el índice de paquetes de Python (PyPI): cuando la app se actualiza sola, y
  una vez al día por defecto para mantener al día las herramientas de descarga, lo que se puede desactivar en el mismo sitio.
- **ntfy.sh**, solo si el usuario activa las notificaciones del teléfono. Está desactivado por defecto.
- **Discord o Telegram**, solo si el usuario configura alertas para un equipo con su propio webhook o
  bot. Está desactivado por defecto, y solo se envía el texto de las alertas elegidas.

La app del teléfono, también desactivada por defecto, la sirve el propio PC del usuario a dispositivos de la propia
red del usuario y no envía nada a internet.

La declaración completa está en la [página de privacidad](https://tthostkit.github.io/privacy.html), y el
instalador enlaza a ella antes de instalar nada.

## Installing and removing

El instalador dice qué va a añadir (accesos directos e inicio con Windows, cada uno con su propia
casilla) antes de hacer nada, no necesita derechos de administrador y registra un desinstalador
en Windows Settings → Apps. Al desinstalar se conservan las grabaciones, los datos y los ajustes del usuario.

## Reporting a problem

Si crees que un archivo firmado para este proyecto incumple las reglas de SignPath, escribe a
support@signpath.io. Para cualquier otra cosa, [abre una incidencia](https://github.com/tthostkit/tthostkit/issues).
