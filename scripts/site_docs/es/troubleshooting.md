# Solución de problemas

## Empieza aquí: tres comprobaciones que resuelven la mayoría de los problemas

1. **Mira Logs.** About → **Open logs** (o Ctrl+Shift+G) dice qué falló y por qué, con palabras sencillas. Los archivos están en `<data folder>\Logs`.
2. **Mira la parte de abajo de la barra lateral.** Dice si la app está vigilando, en pausa, sin conexión o limitada por TikTok.
3. **Comprueba la versión.** **About** la muestra y tiene el botón de actualizar. Muchos fallos ya están corregidos en la versión más reciente.

Busca tu problema abajo según dónde ocurre. Cada fila dice qué ves, por qué y qué hacer.

- [Instalar y arrancar](#installing-and-starting)
- [Idioma](#language)
- [Conectar con TikTok](#connecting-to-tiktok)
- [Alertas en el PC](#alerts-on-the-pc)
- [Alertas en tu teléfono](#alerts-on-your-phone)
- [La app del teléfono](#the-phone-app)
- [Grabación](#recording)
- [Ver y repetir](#watching-and-replay)
- [Personas, listas y cifras](#people-lists-and-numbers)
- [Almacenamiento](#storage)
- [Actualizar](#updating)
- [En un Mac](#on-a-mac)
- [Restablecer los ajustes](#reset-the-settings)
- [Informar de un problema](#report-a-problem)

## Instalar y arrancar

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| Un cuadro azul: **Windows protected your PC** | El instalador no está firmado con un certificado de pago, así que Windows avisa, como con cualquier programa nuevo de un desarrollador pequeño | Haz clic en **More info** y luego en **Run anyway**. Puedes comprobar el archivo antes: mira "Check your download" en la [página de descarga](https://tthostkit.github.io/download.html). |
| La línea de PowerShell lo descargó todo y luego no se configuró nada | Una copia antigua de la línea de instalación no podía ejecutar su configuración en un PC con la política de scripts predeterminada de Windows | Ejecuta la misma línea otra vez: ahora inicia la configuración de una forma que esa política permite, y lo dice claramente si falla un paso. |
| La instalación parece atascada durante minutos | La primera instalación descarga las piezas sobre las que funciona la app | Déjala. Necesita internet y suele tardar unos minutos. |
| La app no arranca | Sus archivos o paquetes están dañados | Ejecuta el instalador otra vez; repara la app y conserva tus datos y ajustes. Luego mira `Logs\tthostkit.log`. |
| El icono del Escritorio no hace nada, o hay dos | Tu Escritorio se comparte entre PC mediante OneDrive, y el icono se creó en otro PC | Usa el icono llamado **TT HostKit (nombre de este PC)**, o la entrada del menú Inicio. Desde la versión 2.0.6 el instalador da a cada PC su propio icono. |
| La app se abre pero no muestra cuentas ni datos | Está leyendo otra carpeta de datos | Settings → Storage → **Data folder**: vacío significa la predeterminada. Apúntala otra vez a la carpeta que contiene tus datos y reinicia. |
| Falta en el menú una página que usaba | Se ocultó con **Show these areas** | Settings → Essentials → **Show these areas**: vuelve a activarla. No se borró nada. |
| Logs no está en el menú | Pasó a About | About → **Open logs**, o Ctrl+Shift+G. |
| Ctrl+número abre una página distinta a la de antes | Los números siguen el menú, que ganó Recordings | Ctrl+1 a Ctrl+9 son Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 es About. |
| La ventana se cierra pero la app sigue en marcha | Es el ajuste **Close button hides to tray** | Clic derecho en el icono de la bandeja → **Quit**, o desactiva el ajuste en Settings → General. |

## Idioma

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La app está en un idioma que no sé leer | Se eligió un idioma por error, o la app tomó el idioma del PC | Clic derecho en el icono de la bandeja → la entrada con el globo que termina en "· Language" → **English**, la primera de la lista. O abre Settings → General: el botón marcado **English** junto al primer ajuste siempre está escrito en inglés. La app cambia al instante. |
| Las letras se ven como cuadros vacíos | El PC no tiene una fuente para esa escritura. Windows 11 tiene una para cada idioma de la app; un Windows más antiguo puede no tenerla | Vuelve al inglés como en la fila de arriba. Añadir el idioma en Ajustes de Windows → Hora e idioma puede instalar sus fuentes; luego elígelo otra vez. [Infórmanos](#report-a-problem) con el idioma y tu versión de Windows. |
| Algún texto sigue en inglés | El chat, los nombres y los nombres de los regalos se muestran como los envía TikTok; unos pocos botones del sistema (Yes, No, Cancel) y las palabras clave que se escriben siguen en inglés; la ayuda y el sitio web solo están en inglés | Es lo esperado. Una frase entera de la app que quede en inglés es una traducción que falta: [infórmanos](#report-a-problem). Mira [¿Por qué sigue en inglés parte del texto?](faq.md#why-is-some-text-still-in-english) |
| Una traducción es incorrecta o suena rara | Las traducciones se hicieron con máquina y aún no las han revisado hablantes nativos | [Infórmanos](#report-a-problem), o corrígela tú: mira [Una traducción es incorrecta. ¿Cómo la corrijo?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Una ventana se quedó en el idioma anterior después de cambiarlo | Una ventana que está abierta por su cuenta (una repetición, el co-pilot, el visor del live) conserva su texto | Cierra esa ventana y ábrela otra vez. |
| Una alerta antigua en Activity está en otro idioma | Las alertas se guardan en el idioma en que se crearon | Es lo esperado. Las alertas nuevas usan el idioma nuevo. |
| La app del teléfono está en un idioma distinto al del PC | Se eligió un idioma en ese teléfono | En el teléfono: More → Language → **Same as the PC**. |
| Un ajuste ignora la palabra que escribí | Cuando un ajuste enumera palabras clave que escribir, solo entiende las palabras en inglés que se muestran | Escribe la palabra en inglés que se muestra en la ayuda de una línea del ajuste. |

## Conectar con TikTok

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La barra lateral dice **Offline - TikTok unreachable** | La VPN está apagada, o TikTok está bloqueado en tu red | Conecta la VPN, o configura un proxy en Settings → Network. Las comprobaciones se reanudan solas. |
| Una cuenta muestra **Issue** | Nombre de usuario incorrecto, la cuenta se eliminó o se bloqueó, o un bloqueo temporal | Abre la cuenta para leer el último problema y luego pulsa **Check now**. Si el nombre de usuario cambió, añade la cuenta otra vez con su nombre nuevo. |
| Todas las cuentas fallan en las comprobaciones de perfil o de publicaciones | TikTok cambió su sitio web | About → **Update download tools** y luego reinicia. Si sigue, [infórmanos](#report-a-problem). |
| La barra lateral o una cuenta dice **TikTok is limiting checks** | TikTok responde por ahora sin datos, normalmente tras muchas peticiones desde tu conexión | No hay nada que hacer: esas comprobaciones descansan 15 minutos, luego más, y se reanudan solas. El descanso se recuerda si reinicias la app, así que reiniciar no lo acorta. Los lives, el chat y la grabación suelen seguir funcionando. Si sigue ocurriendo, sube los intervalos en Settings → Monitoring. |
| Demasiadas peticiones, o páginas de comprobación de bots | Los intervalos son demasiado cortos para el número de cuentas | Sube los intervalos en Settings → Monitoring. |
| **Add account** dice "Not a username" | Solo se aceptan @usuarios y enlaces tiktok.com/@nombre | Pega el nombre de usuario (letras, dígitos, _ y ., de 2 a 24 caracteres) o el enlace del perfil. No sirve el enlace de un vídeo ni un enlace para compartir. |
| Una cuenta dice que **is private now** | Su propietario la hizo privada | No se puede leer nada mientras es privada. La app sigue comprobando en silencio y continúa si vuelve a ser pública. |

## Alertas en el PC

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| No hay ventanas emergentes | No molestar o Asistente de concentración de Windows está activado, o las ventanas emergentes están desactivadas para esta app | Ajustes de Windows → Sistema → Notificaciones → **TT HostKit**: activado. En la app, comprueba Settings → Notifications y que **Quiet**, al final de la barra lateral, no esté activado. |
| No hay ventanas emergentes de una cuenta | Las alertas están desactivadas para esa cuenta | Abre la cuenta → sus ajustes → **Alerts on**. |
| Las ventanas emergentes llegan pero sin sonido | **Toast sound** está desactivado, o el sonido está en ninguno | Settings → Notifications → **Toast sound** y **Which sound**. |
| Mi propio archivo de sonido no se reproduce | El archivo se movió o no es un .wav | Elígelo otra vez en Settings → Notifications → **My own sound file**. Un archivo que falta vuelve al sonido de Windows. |
| No llega nada por la noche | Quiet hours | Settings → Notifications → **Quiet**. |
| Las alertas de voz no dicen nada | El co-pilot está cerrado, las alertas de voz están desactivadas o silenciadas, o el PC no tiene ninguna voz instalada | Las alertas de voz funcionan solo mientras el co-pilot está abierto para ese live. Haz clic en el botón del altavoz del co-pilot. Sin ninguna voz instalada, elige sonidos, o añade una voz en los ajustes de voz de Windows. |
| No llega nada a Discord ni a Telegram | El canal está desactivado, el enlace o el token es incorrecto, o esa alerta no está marcada | Settings → Notifications → **Alerts for a team** → **Send a test message**. Luego marca la alerta en la columna de Discord o de Telegram de la tabla Events, bajo Advanced. Do not disturb, las horas de silencio y el "Alerts on" de una cuenta también las retienen. |

## Alertas en tu teléfono

La guía completa, con la configuración, es [TT HostKit en tu teléfono](phone.md#part-1-phone-alerts).

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La prueba nunca llega | El teléfono no está suscrito a este canal | Settings → Notifications: escanea el código otra vez en la app ntfy, activa **ntfy push to phone** y pulsa **Send test to phone**. |
| La prueba llega, las alertas reales no | El interruptor del teléfono de ese evento está desactivado | Settings → Notifications: activa la columna del teléfono de los eventos que quieras. |
| Las alertas llegan tarde en Android | El teléfono pone ntfy en reposo para ahorrar batería | Ajustes de Android → Apps → ntfy → Batería → **Sin restricciones**. |
| Las alertas se detuvieron tras **New topic** | El teléfono sigue escuchando el canal antiguo | Escanea el código nuevo. |

## La app del teléfono

La guía completa, con la vinculación, es [TT HostKit en tu teléfono](phone.md#part-2-the-phone-app).

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La página nunca carga en el teléfono | Redes distintas, el firewall o una VPN | El mismo Wi-Fi que el PC (no datos móviles, no una red de invitados). Permite **Python** en redes **Privadas** en el Firewall de Windows. Si el PC usa una VPN, activa su "allow local network access". |
| Aparece **Pair this phone** | Este teléfono no tiene clave, o la clave se cambió | Escanea el código en Settings → Phone app. |
| Funcionaba ayer, hoy no | El PC está en suspensión, la app está cerrada o la dirección del PC cambió | Despierta el PC, abre la app y escanea el código otra vez. |
| Settings dice que **could not start on this port** | Otro programa usa el puerto | Settings → Phone app → **Port**: prueba 8788. |
| Un ayudante ve **View only** y ningún botón | Se le añadió con acceso de solo mirar | Settings → Phone app → People who can connect → **Full access** junto a su nombre. |
| Las notas sobre espectadores no aparecen en el teléfono | Se quedan en el PC hasta que las compartes | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Todos los vinculados podrán entonces leerlas. |
| **Send to phone** dice "Not ready to send" | La app del teléfono está desactivada o no está en marcha | Settings → Phone app: actívala y vincula el teléfono una vez. |
| Una grabación no se reproduce en el teléfono | No es un MP4, o el teléfono no puede decodificarla | Settings → Live → **Recording format** → MP4 para las grabaciones futuras. Reproduce esta en el PC. |

## Grabación

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La grabación no empieza | Falta ffmpeg | Ejecuta `winget install Gyan.FFmpeg` en PowerShell, o indica su ruta en Settings → Live. En un Mac: `brew install ffmpeg`. |
| La grabación no empieza en la copia de Microsoft Store | La copia de la Store nunca instala ffmpeg por sí misma | Ejecuta `winget install Gyan.FFmpeg` una vez en PowerShell y luego inicia la app otra vez. |
| Los lives no se graban solos | Auto-record está desactivado | Settings → Live → **Auto-record lives**, o actívalo para una cuenta en los ajustes de esa cuenta. Recordings → **Status and missed lives** dice qué cuentas se graban y por qué no se graban las demás. |
| No sé si un live se grabó | La app lleva una lista | Recordings → **Status and missed lives** enumera cada live que no se grabó o se grabó solo en parte, con el motivo, y las veces en que la app no pudo mirar. |
| Aparece "May have been missed", pero nadie estaba en directo | La app solo sabe que no pudo mirar durante veinte minutos o más | No hay nada que hacer. Te dice cuándo la app no estaba vigilando, no que ocurriera un live. |
| Una grabación se detiene tras unas horas | Se alcanzó la duración máxima de grabación | Settings → Live → **Maximum recording length**. Se puede fijar por cuenta. |
| Las grabaciones antiguas desaparecen | **Recordings to keep per account** está fijado, o una regla de limpieza las elimina | Settings → Live: 0 las conserva todas. About → Manage data muestra las reglas de limpieza. Marca una grabación como **Keep for ever** en la página Recordings y nada la elimina. |
| **Clip with captions…** no está, o dice que ffmpeg no puede hacerlo | El live no tiene grabación, o este ffmpeg no tiene filtro de subtítulos | Los clips necesitan una grabación de ese tramo. Instala el ffmpeg completo: `winget install Gyan.FFmpeg`. |
| Las grabaciones son muy grandes | Se conservan exactamente como las envió TikTok | Settings → Live → **Make recordings smaller**. La app reduce cada una después del live. |
| Un live no se grabó y Logs muestra un error de una versión antigua | La copia instalada está desactualizada | About → actualizar, o ejecuta el instalador más reciente. |

## Ver y repetir

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| El visor muestra **Can't play this stream** | La dirección del stream caducó, o el live terminó | Cierra el visor y ábrelo otra vez. |
| La repetición tiene chat pero no vídeo | Ese live, o esa parte, no se grabó | Activa auto-record para conservar el vídeo en el futuro. El chat, los regalos y las cifras se guardan en cada live al que se une la app (Settings → Live → **Auto-connect to live chat**). |
| Un invitado aparece como **Guest #123456** | TikTok da los invitados solo como números | El nombre se rellena cuando chatea, da me gusta o aparece en el ranking, y desde entonces en cada live. |
| La barra de batalla muestra **Host 1234**, no un nombre | La app se unió a mitad de la batalla; TikTok da el nombre de los hosts cuando empieza una batalla | Los nombres aparecen cuando empieza la siguiente batalla y se recuerdan durante ese live. |
| No hay marcador de batalla ni de juego en la repetición de un live antiguo | Los marcadores no se guardaban antes de las versiones 1.4.0 (batallas) y 1.5.0 (puntos de varios invitados) | Los lives guardados desde entonces los tienen. |
| La ventana parpadea la primera vez que se abre Browse | Una versión antigua | Actualiza: esto se corrigió en 2.0.3. |

## Personas, listas y cifras

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La lista de seguidores es más corta que la cifra del perfil | TikTok entrega solo una parte de una lista grande, unas 10.000 personas | Es lo esperado. La app conserva a todos los que le han dado y no marca a nadie como desaparecido salvo que haya vuelto casi toda la lista. |
| Una lista se detiene en 100 filas | Las listas largas se cargan de 100 en 100 | Pulsa **Show more** bajo la lista. |
| Las cifras de dinero parecen incorrectas | El valor de un diamante es una estimación que puedes fijar | Settings → Insights & clips → **Value of one diamond** y **Currency symbol**. Cada cuenta puede tener los suyos. |
| Una vista de analíticas dice que no hay nada que mostrar | No hay lives en el periodo elegido | Elige un periodo más largo arriba en Analytics. |
| Faltan botones o pestañas de Analytics | La ventana es estrecha | Están bajo **More**, **More views** o **More lenses** al final de cada fila. |
| Un archivo de TikTok Studio importa las cifras equivocadas | La app adivinó mal una columna; los nombres de las columnas de TikTok varían | **Remove imported numbers…**, importa otra vez y fija tú cada columna en la vista previa. |
| Un panel está aplastado hasta quedar en una franja | Un divisor guardado antiguo | Arrastra el hueco entre los paneles. Desde 2.2.0 un panel aplastado ya no se recuerda. |

## Almacenamiento

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| El disco se está llenando | Las grabaciones se acumulan | About → **Manage data**: elimina las grabaciones más antiguas que un número de días, o limita su tamaño total. Mira también **Make recordings smaller** y **Recordings to keep per account**. |
| Eliminé una cuenta pero sus archivos siguen | La casilla **Also remove its library** se dejó sin marcar al eliminarla | Los archivos están en la carpeta de datos bajo Recordings, Downloads y ChatLogs, en una carpeta con el nombre de la cuenta. Borra esas carpetas, o añade la cuenta otra vez y elimínala con la casilla marcada. |
| Un mensaje dice que la **database was restored from a backup** | El archivo que guarda las listas (cuentas, lives, actividad) se dañó, por ejemplo por un corte de luz o un disco lleno | No hay nada que hacer. Se puso en su lugar la copia diaria más reciente y el archivo dañado se guardó al lado. Las grabaciones y los archivos de chat son aparte y no se ven afectados; lo que se anotó en las listas después de la copia de ese día falta. |
| Quiero una copia más antigua de la base de datos | La app guarda una al día durante una semana | Cierra la app. En la carpeta de datos, `Backups` contiene un archivo por cada día, con la fecha en su nombre (`tthostkit-<date>.sqlite3`; una copia hecha antes de la versión 2.2 empieza con un nombre más antiguo y funciona igual). Copia la que quieras sobre `tthostkit.sqlite3` en la carpeta de datos y luego inicia la app. |
| `Backups` contiene un par de archivos que terminan en `-wal` y `-shm` que yo no hice | Otra copia de la app, iniciada mientras veía una carpeta de datos vacía, dejó sus archivos auxiliares junto a tu base de datos | No hay nada que hacer. Desde la versión 2.2.1 la app mueve esos archivos auxiliares a `Backups` y abre tu base de datos sin ellos, porque abrir los dos juntos podía vaciarla. No se borra nada, y los archivos auxiliares de tu propia base de datos se dejan como están. |
| La base de datos se llama `tthostkit.sqlite3` y el registro `tthostkit.log`, no los nombres antiguos | La versión 2.2 los renombró | La app renombra los archivos antiguos en su primer arranque tras la actualización. Si un archivo está en uso entonces, lo intenta otra vez en el siguiente arranque; mientras tanto no se pierde nada. |
| Quiero todo en otro disco | La carpeta de datos se puede mover | Cierra la app, mueve la carpeta y luego fija Settings → Storage → **Data folder** en su nuevo lugar. |
| Quiero todo en otro PC | Hay una herramienta para eso | Settings → Storage → **Move to another PC**. Copia una vez y reemplaza las listas del otro PC; no las combina. |
| Tras importar un archivo de otro PC, las listas antiguas han desaparecido | Importar reemplaza cuentas, lives, publicaciones, actividad y personas | La base de datos de antes está en `Backups` de la carpeta de datos, con "replaced" en su nombre. Cierra la app y cópiala sobre `tthostkit.sqlite3` para volver atrás. Las grabaciones y los archivos de chat no se tocaron. |

## Actualizar

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| El botón de actualizar falla | La descarga se interrumpió o no coincidía con su suma de comprobación, o no se pudo instalar un paquete | No se pierde nada: una actualización fallida devuelve la versión anterior. Inténtalo otra vez, o ejecuta el instalador más reciente. |
| "This release is not signed with the project's key; nothing was installed" | La app comprueba la firma de cada actualización y esta no tiene ninguna, o tiene una incorrecta | No se instaló nada y no se pierde nada. Inténtalo más tarde. Si sigue, no instales esa versión a mano: [infórmanos](#report-a-problem). |
| La app volvió a la versión antigua tras actualizar | La versión nueva no pudo arrancar en este PC, así que la app deshizo la actualización | No volverá a instalar esa versión por sí sola durante una semana. Mira Logs para ver el motivo e [infórmanos](#report-a-problem); **Install and restart** en la página About lo intenta otra vez cuando tú lo eliges. |
| La app sigue mostrando la versión antigua | No se ha reiniciado | Clic derecho en el icono de la bandeja → **Quit** y abre la app otra vez. |

## En un Mac

La versión para Mac es una beta que aún no se ha probado en un Mac real. Mira [¿Puedo usarla en un Mac?](faq.md#can-i-use-it-on-a-mac)

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| "No Mac download for this chip yet" | Esa versión no tiene archivos para Mac | Usa la versión más reciente; los archivos para Mac se incluyen desde 2.0.6. |
| La app no se abre en un Mac con chip Apple | La compilación es para Intel y necesita Rosetta | En Terminal: `softwareupdate --install-rosetta` |
| La grabación no empieza | ffmpeg no está instalado | En Terminal: `brew install ffmpeg` (Homebrew está en brew.sh). |
| Falla la grabación de la app, o la imagen sale negra | No se ha permitido al Mac grabar la pantalla | System Settings → Privacy & Security → Screen Recording → permite TT HostKit y empieza otra vez. |
| Un .dmg descargado está bloqueado | No está firmado | Instala con la línea de Terminal en su lugar. |
| La app se cerró sola al salir del modo presentación | Corregido en 2.2.3 | Actualiza a la versión más reciente. Esto solo se vio en comprobaciones automáticas en Mac. |

## Restablecer los ajustes

Cierra la app, renombra `%APPDATA%\TTHostKit\settings.json` (en un Mac: `~/Library/Application Support/TTHostKit/settings.json`) y inicia la app otra vez. Tus cuentas, grabaciones e historial no están en ese archivo y no se tocan.

## Informar de un problema

[Abre una incidencia](https://github.com/tthostkit/tthostkit/issues/new/choose) e incluye:

1. la versión de la app, desde **About**;
2. Windows o Mac, y su versión;
3. lo que hiciste, lo que esperabas y lo que pasó en su lugar;
4. las últimas 50 líneas de `Logs\tthostkit.log`. Quita los nombres de usuario que no quieras hacer públicos.
