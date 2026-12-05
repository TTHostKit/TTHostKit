# FAQ: ¿cómo hago…?

Respuestas cortas, agrupadas según lo que quieres hacer. Cada una dice dónde hacer clic.

Tres cosas funcionan casi en todas partes y conviene aprenderlas primero:

1. **La flecha y los tres puntos** al final de una fila: la flecha la abre, los puntos abren su menú. Un clic derecho abre el mismo menú.
2. **Ctrl+K** salta a cualquier cuenta, espectador, seguidor, página o acción escribiendo unas letras.
3. **Pasa el ratón** por cualquier botón o ajuste para ver un consejo de una línea.

## Contenido

1. [Primeros pasos](#1-getting-set-up)
2. [Cuentas](#2-accounts)
3. [Alertas](#3-alerts)
4. [Ver un live](#4-watching-a-live)
5. [Grabación](#5-recording)
6. [Batallas y juegos](#6-battles-and-games)
7. [Repetir un live pasado](#7-replaying-a-past-live)
8. [Personas: regaladores, espectadores y seguidores](#8-people-gifters-viewers-and-followers)
9. [Cifras para hosts](#9-numbers-for-hosts)
10. [Búsqueda](#10-searching)
11. [Publicaciones e historias](#11-posts-and-stories)
12. [Clips, reels y exportaciones](#12-clips-reels-and-exports)
13. [Moverse por la app](#13-getting-around)
14. [Almacenamiento, limpieza y privacidad](#14-storage-clean-up-and-privacy)
15. [Actualizaciones](#15-updates)
16. [Cuando algo falla](#16-when-something-is-wrong)
17. [Sobre la app](#17-about-the-app)
18. [Capturar y compartir](#18-capturing-and-sharing)
19. [Analíticas e informes](#19-analytics-and-reports)
20. [Ayudas en directo y herramientas para hosts](#20-live-helpers-and-host-tools)
21. [Trabajar en equipo](#21-working-with-a-team)

---

## 1. Primeros pasos

### ¿Cómo la instalo?
La forma más fácil: descarga [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), ábrelo y pulsa **Install**. Windows muestra un aviso azul porque el archivo no está firmado con un certificado de pago: haz clic en **More info** y luego en **Run anyway**.

O pega esto en PowerShell y pulsa Intro:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Instala la app, pone un icono en el escritorio y en el menú Inicio, y la inicia. Consulta [Primeros pasos](getting-started.md).

### ¿Puedo usarla en un Mac?
Sí, como una **beta que aún no se ha probado en un Mac real**. Solo se compila y se prueba en las máquinas Mac de GitHub, así que informa de lo que encuentres. Abre **Terminal**, pega esta línea y pulsa Retorno:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Pone TT HostKit en la carpeta Aplicaciones de tu propio usuario, donde Launchpad y Spotlight la encuentran. No pide contraseña y no instala nada más. Ejecuta la misma línea otra vez para actualizar. Para quitarla, añade ` -s -- --uninstall` al final de la línea; tus grabaciones, datos y ajustes se conservan.

Qué es diferente en un Mac:

- Está en la **barra de menús** de la parte superior de la pantalla, no en una bandeja.
- Las alertas tienen título, texto y sonido, pero no botones ni imagen, y el Mac las lista bajo "Script Editor". La primera alerta puede pedirte que permitas las notificaciones.
- Grabar necesita **ffmpeg**, que no se instala por ti. Con Homebrew: `brew install ffmpeg`.
- Las grabaciones de la propia app llevan solo el sonido de los reproductores de live, repetición y publicaciones.
- La primera vez que grabas la app, el Mac pide permiso para que TT HostKit grabe la pantalla: permítelo en System Settings → Privacy & Security → Screen Recording y vuelve a empezar la grabación.
- La versión es para Mac con Intel. Un Mac con chip Apple la ejecuta mediante Rosetta, que Apple ofrece instalar.
- **Start with Windows** se llama **Start at login**.

### Tengo dos iconos de "TT HostKit" en el escritorio, o el icono no hace nada. ¿Por qué?
OneDrive comparte tu escritorio entre tus PC. Un icono creado en un PC apunta a los archivos de ese PC, así que en el otro no hace nada. Desde la versión 2.0.6 el instalador no toca el icono del otro PC y da a cada PC el suyo, llamado **TT HostKit (nombre del PC)**. Usa el que lleva el nombre de este PC, o la entrada del menú Inicio, que nunca se comparte.

### ¿Necesito una cuenta de TikTok?
No. Todo funciona con páginas públicas, sin iniciar sesión. Iniciar sesión es opcional; consulta [¿Cómo inicio sesión en TikTok?](#how-do-i-sign-in-to-tiktok)

### ¿Cómo hago que arranque con Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** decide si se abre la ventana o si arranca en silencio en la bandeja. Esto funciona también en la copia de Microsoft Store.

### ¿Cómo la mantengo en marcha al cerrar la ventana?
Settings → General → **Close button hides to tray**. Con esto desactivado, cerrar la ventana cierra la app. Para salir desde la bandeja, haz clic derecho en el icono de la bandeja y elige **Quit**.

### ¿Cómo cambio entre oscuro y claro?
Haz clic en **Light** o **Dark** al final de la barra lateral, o elige Settings → General → **Theme**.

### ¿Puedo usar la app en mi idioma?
Sí, si es uno de los 26: inglés, guyaratí, nepalí, árabe, bengalí, chino (simplificado), chino (tradicional), neerlandés, filipino, francés, alemán, hindi, indonesio, italiano, japonés, coreano, malayo, polaco, portugués, ruso, español, tailandés, turco, ucraniano, urdu y vietnamita. Elígelo en uno de tres sitios:

1. la primera pantalla de la configuración, la primera vez que arranca la app;
2. Settings → General → **Language**;
3. clic derecho en el icono de la bandeja → **Language**.

La app cambia al instante, sin reiniciar, y la app del teléfono la sigue. El árabe y el urdu se muestran de derecha a izquierda. Las fechas, los números y los plurales siguen el idioma. Una ventana que ya está abierta por separado, como una repetición o el co-pilot, muestra el nuevo idioma cuando la abres de nuevo. Consulta [Idioma](user-guide.md#language) en la guía de usuario.

### ¿Cómo vuelvo al inglés?
Pulsa el botón marcado **English** junto a la lista de Language (Settings → General, o la primera pantalla de la configuración). Siempre está escrito en inglés, con un globo. O haz clic derecho en el icono de la bandeja → **Language** → **English**, la primera entrada.

### Una traducción está mal. ¿Cómo la corrijo?
Las traducciones se hicieron con máquina y aún no las ha leído un hablante nativo de cada idioma, así que las correcciones son bienvenidas. Hay dos formas:

1. [Abre una incidencia](https://github.com/tthostkit/tthostkit/issues) con el idioma, el texto tal como lo muestra la app, dónde está y qué debería decir.
2. Cámbialo tú mismo: cada idioma es un archivo, `tthostkit/locale/<code>.json`, donde cada texto en inglés tiene su traducción al lado. Corrige el texto y abre una pull request. [La app en otros idiomas](translating.md#8-translating-a-language) tiene los pasos y las reglas, como dejar cada `{placeholder}` tal cual.

### ¿Por qué parte del texto sigue en inglés?
Unas pocas cosas se dejan en inglés o tal como llegaron, a propósito:

1. **El chat, los nombres, los nombres de los regalos y los títulos de los lives** se muestran tal como los envía TikTok. La app no traduce lo que escribe la gente, y tus propias notas quedan como las escribiste.
2. **Algunos botones del propio sistema**, como Yes, No y Cancel, siguen en inglés.
3. **Las palabras clave que escribes.** Donde un ajuste te pide escribir una palabra clave de una lista que muestra, la palabra clave es la palabra en inglés mostrada: la app solo entiende esas.
4. **Los nombres** TT HostKit, TikTok, Discord, Telegram, ntfy y ffmpeg, y los nombres de archivos y carpetas.
5. **El sitio web, esta ayuda y el instalador** están solo en inglés.
6. **Entradas antiguas.** Una alerta que ya está en Activity se queda en el idioma en que se escribió.

Si una frase entera de la propia app está en inglés mientras el resto está traducido, esa traducción falta o se rechazó por tener un fallo: por favor [infórmanos](https://github.com/tthostkit/tthostkit/issues).

### ¿Cómo oculto o fijo la barra lateral?
Haz clic en la chincheta de la parte superior de la barra lateral. Sin fijar, se reduce a iconos y se abre al pasar el ratón.

### Hay demasiados ajustes. ¿Cuáles importan?
Abre Settings → **Essentials**: las dos docenas que la mayoría necesita, en una sola página. Todo lo demás está en su propia sección bajo **Advanced**. El cuadro de búsqueda mira todos los ajustes y te dice cuántos encontró.

### ¿Cómo oculto las partes de la app que nunca uso?
Settings → Essentials → **Show these areas**. Desactiva Browse, Analytics, Search, Activity, Recordings o el live co-pilot y sale del menú. No se borra nada; vuelve a activarlo cuando quieras.

### ¿Cómo vuelvo a ver la configuración del primer arranque?
Settings → Essentials → **Run setup again**, al final de la página. Cambia los mismos ajustes que la página Settings.

### TikTok solo me funciona con una VPN. ¿Hay algo que configurar?
Conecta la VPN y la app la usa. Si usas un proxy en su lugar, introdúcelo en Settings → Network → **Proxy**. Cuando no se puede llegar a TikTok, la barra lateral dice **Offline** y las comprobaciones esperan en vez de fallar.

### ¿Cómo inicio sesión en TikTok?
1. Ve a Settings → **TikTok account** y pulsa **Sign in to TikTok**.
2. Inicia sesión en la propia página de TikTok, que se abre dentro de la app. La app nunca ve ni guarda tu contraseña.
3. Opcional: activa **Use my sign-in for checks** para que las descargas y las comprobaciones usen tu sesión.

Cierra la sesión desde el mismo sitio.

---

## 2. Cuentas

### ¿Cómo veo solo una cuenta en todas partes?
Elígela en el selector de cuenta de la parte superior de cualquier página, junto a Back. Entonces cada página muestra solo esa cuenta, hasta que pulses la **✕** junto al selector o elijas **All accounts**. Las alertas siguen llegando de todas las cuentas. Consulta [Una cuenta, o todas](user-guide.md#one-account-or-all-of-them).

### ¿Cómo añado una cuenta para vigilar?
1. Abre **Accounts** y pulsa **Add account**.
2. Pega un @usuario o un enlace de perfil. Puedes pegar varios a la vez.

Solo se aceptan nombres de usuario y enlaces de perfil de TikTok. Mientras pegas, el cuadro dice qué cuentas va a añadir y qué trozos no son un nombre de usuario. La primera comprobación es silenciosa: las publicaciones existentes se anotan, no se anuncian.

### ¿Cómo mantengo una cuenta al principio de todas las listas?
Ábrela y pulsa **Pin**, o haz clic derecho en ella → **Pin to the top of every list**. Las cuentas fijadas van primero en cada lista de cuentas. **Unpin** desde los mismos sitios.

### ¿Cómo añado a alguien que veo en una lista?
Haz clic derecho en esa persona donde sea (un regalador, un seguidor, un invitado, un nombre del chat) y elige **Start watching this account**.

### ¿Cómo dejo de vigilar una cuenta?
1. Para pausarla, abre la cuenta y desactiva **Monitoring**, o haz clic derecho en ella y elige **Pause monitoring**.
*Cambiado en la 2.3.1 (5 de diciembre de 2026): la papelera ahora está en **More** → **Stop watching and remove…** de la cuenta.*

2. Para quitarla, abre la cuenta y pulsa el icono de papelera. El cuadro cuenta sus archivos guardados; marca **Also remove its library** y van a la Papelera de reciclaje. Una carpeta con grabaciones marcadas Keep for ever se queda donde está.

### ¿Cómo compruebo una cuenta ahora mismo?
Ábrela y pulsa **Check now**, o haz clic derecho en ella y elige **Check now**. **F5** comprueba todas las cuentas.

### ¿Cómo doy a una cuenta sus propios ajustes?
*Cambiado en la 2.3.1 (5 de diciembre de 2026): **Overrides** ahora está en **More** de la cuenta, aquí y en las respuestas de abajo.*

Abre la cuenta y pulsa **Overrides**. Puedes fijar sus propias horas de comprobación, grabación, descargas y alertas. Los ajustes marcados **per account** en la página Settings son los que puedes sobrescribir.

### ¿Cómo veo el historial de seguidores de una cuenta?
Abre la cuenta. La pestaña **Overview** tiene el gráfico de seguidores; elige 24 horas, 7 días, 30 días o todo.

### ¿Por qué una cuenta muestra "Issue"?
Ábrela y lee la línea bajo los botones. Las causas habituales son un nombre de usuario equivocado, una cuenta que pasó a privada o se eliminó, o que TikTok limita las comprobaciones durante un tiempo. Consulta [Cuando algo falla](#16-when-something-is-wrong).

---

## 3. Alertas

### ¿Cómo desactivo las alertas de una cuenta?
Accounts → elige la cuenta → **Overrides** → **Notifications** → cambia **Alerts on** a Custom y desactívalo. Esa cuenta sigue apareciendo en Activity; solo dejan de salir ventanas emergentes y alertas en el teléfono.

### ¿Cómo doy a una cuenta su propio sonido de alerta?
Accounts → elige la cuenta → **Overrides** → **Notifications**. Cambia **Which sound** a Custom y elige un sonido de Windows, **My own sound file** (un .wav que eliges debajo) o **No sound**. **Hear its alert**, arriba, lo reproduce. El sonido para todos los demás está en Settings → Notifications.

### ¿Cómo recibo alertas en el teléfono?
1. Instala la app gratuita **ntfy** desde Play Store o App Store.
2. En Settings → **Notifications**, escanea el código QR con el teléfono y pulsa Subscribe.
3. Activa **ntfy push to phone** y pulsa **Send test to phone**.

Si la prueba no llega, consulta [Alertas en el teléfono: cuando algo falla](phone.md#phone-alerts-when-something-is-wrong).

### ¿Puedo usar TT HostKit en el teléfono?
Sí, en tu wifi de casa. Settings → **Phone app** → activa **Phone app**, luego apunta la cámara del teléfono al código y abre el enlace. El navegador del teléfono muestra quién está en directo, cada live guardado con su grabación y su chat, regaladores y analíticas, y puede iniciar una grabación. No se instala nada y nada va a internet. La guía paso a paso es [TT HostKit en tu teléfono](phone.md#part-2-the-phone-app).

### ¿La app del teléfono es una app aparte? ¿Puedo abrirla en una tableta u otro ordenador?
Es un complemento de la app de tu PC, no una app aparte: el PC vigila y graba, y el complemento lo muestra. Es una página web que sirve tu PC, así que cualquier navegador moderno de tu red doméstica puede abrirla. Una tableta escanea el código como un teléfono. En otro ordenador, pulsa **Copy link** en Settings → Phone app, envíate el enlace y ábrelo allí. Consulta [Ábrela en una tableta u otro ordenador](phone.md#open-it-on-a-tablet-or-another-computer).

### ¿Cómo vinculo un teléfono?
1. Settings → **Phone app** → activa **Phone app**. Si el Firewall de Windows pregunta, permítelo en redes **Private**.
2. Pon el teléfono en el mismo wifi que el PC.
3. Apunta la cámara del teléfono al código de esa página y toca el enlace.

Para ponerla en la pantalla de inicio: en Chrome toca **⋮** → **Add to Home screen**; en Safari toca **Share** → **Add to Home Screen**.

### Mi teléfono no puede abrir la app del teléfono. ¿Por qué?
Casi siempre es una de tres cosas: el teléfono está con datos móviles o en un wifi de invitados en vez del wifi del PC; el Firewall de Windows la bloquea (permite **Python** en redes **Private**); o una VPN en el PC la oculta de tu red doméstica (activa "allow local network access" de la VPN). Cada caso, con su solución, está en [La app del teléfono: cuando algo falla](phone.md#the-phone-app-when-something-is-wrong).

### ¿Puede otra persona abrir mi app del teléfono?
Solo con una clave de vinculación, y solo desde tu propia red. Tu propia clave está dentro del código que escaneas: no compartas una foto de él. Si pudo filtrarse, pulsa **New key** en Settings → Phone app: eso cambia solo tu propio código, así que los teléfonos vinculados con él escanean el nuevo, y las personas que añadiste conservan sus propios enlaces. Para dejar entrar a un ayudante, no le des tu código: [dale un enlace propio](#how-do-i-let-a-helper-use-the-phone-app). La app del teléfono nunca puede borrar nada, y con **Let the phone make changes** desactivado solo puede mirar.

### ¿Cómo repito un live en el teléfono?
En la app del teléfono abre **Replays**, toca un live marcado **Recorded** y pulsa reproducir. El chat, los regalos y las batallas avanzan al compás del vídeo; toca cualquier línea, momento destacado o invitado para saltar allí. Las grabaciones guardadas como MP4 se reproducen en un teléfono.

### ¿Cómo elijo de qué quiero recibir alertas?
Settings → Notifications tiene una fila por cada tipo de evento, con un interruptor para las ventanas emergentes de Windows y otro para tu teléfono. Los eventos son: salió en directo, terminó el live, nueva publicación, nueva historia, se unió un invitado, una cuenta vigilada es invitada en otro live, una persona vigilada vista en una audiencia, una palabra clave dicha en el chat, cambio de apodo, biografía o avatar, hito de seguidores, grabación terminada, un live que no se grabó, una publicación que despega, un live planeado a punto de empezar, publicación descargada, errores repetidos, actualización de la app, resumen semanal. Algunas filas están bajo **Advanced** en esa página.

### ¿Cómo silencio las alertas un rato?
Haz clic en **Quiet** al final de la barra lateral, o haz clic derecho en el icono de la bandeja y elige **Do not disturb**. Las comprobaciones siguen; solo se detienen las alertas.

### ¿Cómo recibo una alerta cuando se dice una palabra en el chat de un live?
Settings → Live → **Chat keywords to alert on**. Escribe las palabras separadas por comas, por ejemplo tu nombre o "collab". La coma de un teclado japonés, chino, árabe o urdu funciona igual que la normal.

### ¿Cómo recibo una alerta cuando una persona concreta aparece en el live de otro?
Settings → **Guests & audience** → **Extra people to spot**. Escribe sus @usuarios. Las personas que ya vigilas se detectan automáticamente. La app ve a quienes chatean, regalan, dan me gusta, siguen, comparten o puntúan; no puede ver por su nombre a los espectadores silenciosos, salvo que TikTok informe de que entran.

### ¿Cómo recibo una alerta cuando alguien se une a un live como invitado?
Los invitados de los hosts vigilados se detectan automáticamente. Para que te avisen de todos los invitados, activa Settings → Guests & audience → **Alert on every guest**.

### ¿Cómo cambio la rapidez con que nota las cosas?
*Corregido el 5 de diciembre de 2026: desde la versión 2.2.1 los lives se comprueban cada minuto por defecto, no cada 2 minutos como dice la línea siguiente.*

Settings → **Monitoring**. Por defecto los lives se comprueban cada 2 minutos, los perfiles cada 15, las publicaciones cada 20 y las historias cada 30. Tiempos más cortos en muchas cuentas arriesgan que TikTok te limite.

Alrededor de la hora del día en que una cuenta suele salir en directo (desde media hora antes hasta una hora después, según sus lives de las últimas cuatro semanas) sus comprobaciones de live se hacen el doble de a menudo, nunca más a menudo que cada 30 segundos. Desactívalo con Settings → Monitoring → **Check more often near usual live times**. Una sola búsqueda fallida de un live se reintenta tras 15 segundos; tras fallos repetidos la espera más larga es de 10 minutos. Mientras no se pueda llegar a TikTok en absoluto, la app prueba la conexión cada 20 segundos.

**Tras actualizar a 2.2.1 mis intervalos cambiaron.** Donde tus ajustes aún tenían los valores por defecto antiguos (120 segundos para los lives, 3600 segundos para la espera más larga, 60 segundos para la prueba de conexión), pasaron una vez a los nuevos. Un valor que habías elegido tú se dejó como estaba, y puedes volver a poner los valores antiguos en Settings → Monitoring.

### No me salen ventanas emergentes en Windows. ¿Por qué?
Revisa Windows Settings → System → Notifications → TT HostKit, y desactiva No molestar o Asistente de concentración. Luego pulsa **Test Windows toast** en Settings → Notifications.

---

## 4. Ver un live

### ¿Cómo veo un live?
1. Abre **Live**. Las personas que están en directo están arriba de la lista.
2. Haz clic en una. El vídeo se reproduce a la izquierda con pestañas a la derecha.

Un botón **Watch** aparece también en el Dashboard, en la alerta y en cada menú de clic derecho mientras alguien está en directo.

### ¿Qué son las pestañas junto al vídeo?
| Pestaña | Qué muestra |
|---|---|
| Chat | Comentarios, regalos, seguimientos y entradas según ocurren |
| Gifts | Cada regalo, el más reciente primero |
| Top gifters | Todos los que han regalado desde que la app se conectó, con diamantes, regalos y porcentaje |
| Ranking | La clasificación propia de TikTok para la sala |
| People | Todos los vistos en la sala y lo que hizo cada uno |
| Guests | Quién está en pantalla con el host |
| Stats | Viendo ahora, pico, espectadores totales, tiempo, comentarios, regalos, diamantes, regaladores, seguimientos, me gusta |

### ¿Cómo veo los mejores regaladores y las cifras completas de todo un live grabado?
Abre la repetición y elige la pestaña **Whole live**. Tiene las cifras finales, la clasificación completa de regaladores, cómo se repartieron los regalos, los regalos más grandes, los tipos de regalo, las batallas, los juegos y los que más chatearon. En la pestaña **Top gifters**, cambia de **Up to this moment** a **Whole live** para ver la clasificación final.

### ¿Por qué Top gifters es distinto de Ranking?
Miden cosas distintas. **Top gifters** es el recuento propio de la app de los diamantes de los regalos que vio tras conectarse. **Ranking** es la clasificación de TikTok en puntos de TikTok, que puede incluir regalos de antes de que la app se uniera. TikTok envía solo los primeros del momento; la app conserva a todos los que ha clasificado.

### ¿Puedo ver a todos los que están mirando?
Ninguna herramienta puede listar a todos los espectadores silenciosos. La pestaña **People** lista a todos los que TikTok informa: quienes chatean, regalan, dan me gusta, siguen, comparten, entran o puntúan. Fíltrala por Gifters, Chatters, Followed or shared, Likers u Only watched.

### ¿Cómo busco a alguien desde el chat?
Haz clic o clic derecho en su nombre en el chat. El menú ofrece su perfil, su Gifter profile, sus comentarios y regalos, y Start watching.

### ¿Cómo marco un momento para volver a él?
Pulsa **Mark** en el visor, o **Ctrl+M**. Las marcas aparecen como momentos destacados de ese live.

### ¿Cómo abro su página de TikTok?
Pulsa **Profile**, o el botón de brújula del visor. Se abre en el navegador propio de la app (la página **Browse**).

### ¿Cómo hago que el visor se abra solo cuando alguien sale en directo?
Settings → Live → **Auto-open live viewer**. Usa Overrides para hacerlo solo en una cuenta.

---

## 5. Grabación

### ¿Cómo hago que las grabaciones ocupen menos espacio?
Settings → Live → **Make recordings smaller**. Cuando termina un live, la app vuelve a codificar la grabación al nivel que elijas: Light, Balanced, Strong, Smallest o Custom con tus propios números. Usa el procesador un rato y nunca toca una grabación hasta que la más pequeña esté completa. Para hacerlo solo en una cuenta, ajústalo en los Overrides de esa cuenta → Live & recording.

### ¿Cómo conservo solo las últimas grabaciones de una cuenta?
Settings → Live → **Recordings to keep per account**. 0 las conserva todas. Con 5, la sexta más reciente y las anteriores van a la Papelera de reciclaje tras cada nueva grabación. Cada cuenta puede tener su propio número en sus Overrides.

### ¿Cómo grabo un live?
Pulsa **Record** en el visor. El botón muestra claramente cuándo la grabación está activa. Púlsalo otra vez para parar.

### ¿Cómo grabo cada live automáticamente?
Settings → Live → **Auto-record lives**. Para grabar solo algunas cuentas, déjalo desactivado y actívalo en los **Overrides** de cada cuenta.

### ¿Dónde van las grabaciones?
`Recordings\<username>` dentro de tu carpeta de datos. En la app: la página **Recordings** lista cada grabación de cada cuenta, y la pestaña **Recordings** de una cuenta lista las suyas. About → Locations muestra la carpeta.

### ¿Qué necesito para grabar?
ffmpeg. Si la grabación no empieza, ejecuta `winget install Gyan.FFmpeg`, o indica la ruta en Settings → Live → **ffmpeg**.

La copia de Microsoft Store nunca instala ffmpeg por sí misma (las apps de la Store no pueden descargar programas), así que en esa copia instálalo una vez con la línea de arriba.

### ¿Cómo evito que las grabaciones llenen mi disco?
1. Settings → Live → **Maximum recording length** y **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) puede quitar grabaciones más antiguas que un número de días, o mantener las grabaciones por debajo de un tamaño.

### ¿Puedo reiniciar la app mientras graba?
Sí. Salir desde la bandeja, o reiniciar tras una actualización, termina primero el archivo de grabación. Se empieza un archivo nuevo cuando la app vuelve a conectarse, y Replay une ambos en una sola línea de tiempo.

### ¿Dónde veo todas las grabaciones?
Abre **Recordings** en el menú (Ctrl+5): cada grabación de cada cuenta, la más reciente primero. Busca por nombre o fecha, o elige una cuenta. **Play** la abre con su chat y sus regalos.

### ¿Cómo sé que la grabación funciona?
Recordings → **Status and missed lives**. La tarjeta dice **Recording**, **Armed** o **Not armed** en una frase, lista qué cuentas se graban solas y por qué las demás no, y muestra el espacio libre de la unidad de grabaciones.

### ¿Cómo me aseguro de que una grabación nunca se borre?
En la página **Recordings** selecciónala y pulsa **Keep for ever** (también está en el menú de tres puntos, y en la pestaña Recordings de una cuenta). Ninguna limpieza la quita, ni el chat y los regalos de su live, digan lo que digan las reglas, y "Recordings to keep per account" la salta. Borrarla a mano te pregunta antes por su nombre.

### ¿Cómo sé que un live no se grabó?
Recibes una alerta que dice por qué, por ejemplo que el disco estaba lleno o que no se encontró ffmpeg, y el live aparece en **Recordings → Status and missed lives** y en el Dashboard. Un live grabado solo en parte también aparece, con lo que falta.

### La app estuvo cerrada anoche. ¿Me perdí un live?
La app no puede saberlo, así que lo dice: las cuentas que grabas reciben una nota "may have been missed" con las horas en que estuvo cerrada, en Recordings → Status and missed lives. Solo se anota cuando la app estuvo ausente veinte minutos o más, y no hay alerta para ello.

### ¿Cómo paso una grabación al teléfono?
En la página Recordings pulsa los tres puntos de la grabación → **Send to phone…** y escanea el código con un teléfono vinculado a la app del teléfono, en el mismo wifi. Se reproduce allí y el navegador del teléfono puede guardarla. En ese código no hay clave, así que a un teléfono no vinculado se le pide vincularse primero. La app del teléfono debe estar activada.

---

## 6. Batallas y juegos

### ¿Cómo veo el marcador de una batalla?
Abre el live. Cuando el host está en una batalla aparece una barra de marcador sobre el vídeo con ambas puntuaciones, el tiempo restante y los mejores seguidores de cada lado. Muestra el resultado cuando termina la batalla.

### ¿Y las batallas por equipos?
La barra trata a cada equipo como un lado, con el nombre de sus hosts, con los totales del equipo y los puntos de cada host debajo. Con tres o más hosts o equipos se convierte en una lista clasificada. TikTok da el nombre de los hosts cuando empieza una batalla, así que si entras a mitad de una batalla un host sin nombre aparece como "Host" con el final de su id hasta que empiece la siguiente batalla.

### ¿Qué es el tablero en un live con varios invitados?
Cuando hay varias personas en pantalla, TikTok da puntos a cada una. La app los muestra como un tablero clasificado sobre el vídeo: todos los que están en pantalla, el mejor primero, con el host marcado.

### ¿Se guardan las puntuaciones?
Sí, con el chat, desde la versión 1.4.0 (batallas) y 1.5.0 (puntos de varios invitados). Replay las muestra en el momento que se reproduce, y la pestaña **Stats** de un live pasado lista sus batallas y juegos. Los lives guardados por versiones anteriores no tienen puntuaciones guardadas.

---

## 7. Repetir un live pasado

### ¿Cómo repito un live pasado?
1. Abre **Live** y elige la cuenta (las cuentas sin conexión aparecen bajo las que están en directo).
2. Elige **Past lives** y abre el live: pulsa la flecha al final de su fila, o haz doble clic.
3. La pestaña **Replay** reproduce la grabación con el chat y los regalos avanzando al compás.

También puedes abrir una grabación en la página **Recordings**, o hacer clic derecho en cualquier live pasado y elegir **Replay with chat and gifts**.

### ¿Qué puedo hacer en Replay?
1. Haz clic en cualquier línea para saltar allí con el vídeo.
2. Usa la línea de tiempo: el morado es lo grabado, las marcas amarillas son los regalos más grandes, las azules son invitados que se unen, el rojo marca el inicio o el fin de una batalla. Acércate a una marca para leer qué es; haz clic para saltar justo antes. La leyenda bajo la barra nombra los colores.
3. Usa las mismas pestañas que en un live. Cada una muestra el live tal como estaba en el momento que se reproduce, así que Top gifters y Ranking se llenan según avanza la grabación.
4. Filtra el chat por tipo, o búscalo.
5. Cambia la velocidad hasta 4×. **Space** reproduce y pausa; **Left** y **Right** mueven 10 segundos.

### ¿Y si el live no se grabó?
Replay sigue funcionando. Recorre el chat y los regalos con su propio reloj, sin vídeo.

### ¿Dónde está la lista de mejores regaladores de todo un live?
Abre el live pasado y haz clic en la pestaña **Gifts** junto a Replay. **Top gifters** es la primera tabla. En el propio Replay, la pestaña **Top gifters** muestra la clasificación hasta el momento que se reproduce.

### ¿Cómo salto directamente a un regalo, un invitado o un momento destacado?
Haz doble clic en él en las pestañas **Gifts**, **People** o **Stats** del live pasado. Replay se abre en ese momento.

### ¿Cómo veo las cifras de un live pasado?
La pestaña **Stats** del live pasado: tiempo en directo, pico de espectadores, comentarios, diamantes, ganancias estimadas, nuevos seguidores, un gráfico minuto a minuto, batallas, juegos y momentos destacados.

---

## 8. Personas: regaladores, espectadores y seguidores

### ¿Cómo lo averiguo todo sobre un regalador?
Haz clic derecho en él en cualquier lista y elige **Gifter profile**. Muestra:

1. su segmento (whale, regular, new, lapsed, one-time, occasional) y si su generosidad sube o se apaga;
2. diamantes, valor estimado, puesto y porcentaje, lives en que dio, media por live y mayor regalo;
3. en qué momento de un live suele dar, y cuánto durante batallas o con un invitado en pantalla;
4. una tabla live a live y sus regalos favoritos.

Elige **All time**, 90, 30 o 7 días, o **One live** arriba; todas las cifras se ajustan.

### ¿Cómo veo quiénes son mis mayores seguidores?
Analytics → Gifters → **Gifters** lista a cada regalador con segmento y tendencia; filtra por segmento o busca por nombre. Gifters → **Supporters** lista a todos los que regalaron o chatearon.

### ¿Cómo veo quién da más y quién se está alejando?
Analytics → Gifters → Gifters tiene las listas **Rising**, **Slipping away** y **New gifters**, y **Who comes back**: de los regaladores nuevos de cada live, cuántos dieron otra vez.

### ¿Cómo encuentro a los seguidores que dejaron de venir?
Analytics → Gifters → Supporters → **Gone quiet** lista a los mejores seguidores que se perdieron tus últimos lives. Fija cuántos en Settings → Insights & clips → **Gone quiet after**.

### ¿Cómo guardo una nota privada sobre un espectador?
Analytics → Gifters → Supporters → abre al espectador y escribe en el cuadro de nota. Las notas se quedan en tu PC, salvo que actives **Show notes about viewers in the phone app** (Settings → Phone app); entonces todos los vinculados con la app del teléfono pueden leerlas. El cuadro dice cuál es el caso: "Private note (only on this PC)" o una nota que los vinculados pueden leer.

### ¿Cómo veo los seguidores y los seguidos de una cuenta?
Abre la cuenta y elige **Followers** o **Following**. La lista muestra 100 a la vez con **Show more**, y **Search** llega a toda la lista. **No longer listed** muestra a quienes se fueron.

### ¿Cómo exporto los seguidores a una hoja de cálculo?
Abre la cuenta → Followers (o Following) → **Export CSV**.

### ¿Por qué la lista de seguidores tiene menos gente de la que dice el perfil?
TikTok entrega solo una parte de una lista grande, y una parte distinta cada vez. La app conserva a todos los que le han dado. Por eso nadie se marca como "no longer listed" salvo que haya vuelto casi toda la lista.

### ¿Cómo abro el perfil de TikTok de alguien?
Haz clic derecho en la persona y elige **View profile** (dentro de la app) o **Open profile in web browser**. Hacer doble clic en un seguidor o en un espectador clasificado hace lo mismo.

### ¿Cómo veo todo lo que una persona dijo o envió?
Haz clic derecho en la persona y elige **Find their comments and gifts**. Search se abre sobre esa persona en cada live guardado.

---

## 9. Cifras para hosts

Todo lo de aquí se calcula a partir de los lives a los que la app estuvo conectada. Vigila tu propia cuenta para obtener tus propias cifras.

### ¿Cómo veo cómo van mis lives en general?
Analytics → Host → **Scorecard**. Da las conclusiones en frases sencillas, ocho cifras clave con el cambio de lo reciente frente a lo anterior, un gráfico live a live que puedes cambiar entre nueve medidas, cada live en una tabla, la fidelidad de la audiencia y tu récord de batallas.

### ¿Cómo veo el informe de un live?
Analytics → Host → **Broadcasts** → haz clic en el live; su informe aparece debajo. O ábrelo desde Live → Past lives.

### ¿Cómo veo qué regalos recibo?
Analytics → Gifters → **Gifts**: totales y valor, mejores regaladores, tipos de regalo, regalos más grandes, tamaños de regalo, cuándo llegan los regalos, rachas y segmentos de regaladores.

### ¿Cómo veo qué live o publicación trajo seguidores?
Analytics → Audience → **Followers**. Cada ganancia o pérdida se atribuye al último live o publicación anterior. La lista de seguidores se vuelve a leer una vez al día, así que un cambio se conoce solo con ese margen.

### ¿Cómo veo cómo va una publicación?
Analytics → **Posts**. Scoreboard compara cada publicación con lo habitual, y **Post by post** muestra la curva de una publicación. Las vistas y los me gusta se muestrean con el tiempo, así que las curvas se van construyendo desde el día en que empiezas.

### ¿Cómo veo qué invitados ayudan?
Analytics → Audience → **Guests** compara el tiempo en pantalla de cada invitado con el resto del mismo live, y muestra la audiencia compartida entre los hosts que vigilas.

### ¿Cómo encuentro mi mejor hora para salir en directo?
Analytics → Host → **Best times**: un mapa de calor de semana por hora. Una hora necesita al menos 10 minutos de tiempo en directo para contar.

### ¿Cómo uso el co-pilot durante mi propio live?
Pulsa **Co-pilot** en Analytics, o el botón del ojo en el visor. Una ventana pequeña se queda encima mostrando preguntas sin responder, seguidores que vuelven, personas que chatean por primera vez y tu meta. Haz clic en una pregunta cuando la hayas respondido. Fija tu meta en Settings → **Live co-pilot**.

### ¿Cómo recibo el resumen semanal?
Pulsa **Weekly digest** en Analytics para hacerlo ahora. También se hace el día y a la hora de Settings → **Weekly digest**, y el titular puede ir a tu teléfono.

---

## 10. Búsqueda

### ¿Cómo encuentro un comentario, regalo o persona en cualquier live guardado?
Abre **Search**. Escribe palabras y luego acota:

1. por tipo: chat, regalos, seguimientos, invitados o batallas;
2. por cuenta y por periodo;
3. por persona (**From**);
4. por tamaño de regalo (**Gifts from N diamonds**).

Haz doble clic en un resultado para repetir ese momento exacto. **Export CSV** guarda los resultados.

### ¿Cómo encuentro los regalos más grandes de todos mis lives?
Search → **Gifts** → fija **Gifts from 500 diamonds** (o cualquier tamaño).

### ¿Cómo busco lo que la app notó, no lo que se dijo?
Abre **Activity** y usa sus filtros y su cuadro de búsqueda. Haz clic derecho en una entrada para **Replay this moment of the live**.

### ¿Cómo salto rápido a una cuenta o página?
Pulsa **Ctrl+K** y escribe. Encuentra cuentas, espectadores, seguidores, páginas y acciones.

---

## 11. Publicaciones e historias

### ¿Cómo guardo las publicaciones nuevas automáticamente?
Está activado por defecto: Settings → Posts → **Auto-download new posts** y **Auto-download stories**. Las historias desaparecen tras 24 horas, así que se guarda cada historia encontrada.

### ¿Cómo guardo las publicaciones que existían antes de añadir la cuenta?
Settings → Posts → **Download existing posts at first check**, antes de añadir la cuenta. Para una cuenta ya añadida, haz clic derecho en cualquier publicación y elige **Download all not yet saved**.

### ¿Cómo guardo o abro una publicación?
Haz clic derecho en ella para **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** y **Copy link**.

### ¿Cómo veo una publicación dentro de la app?
Abre **Browse**, elige la cuenta y haz clic en un vídeo. Se reproduce en el panel de la derecha.

### ¿Dónde están las publicaciones guardadas?
`Downloads\<username>` en tu carpeta de datos, o la pestaña **Posts & stories** de la cuenta.

### ¿Cómo le fue a una publicación frente a lo habitual?
Analytics → Posts → **Scoreboard** lista cada publicación con sus vistas, me gusta y tasa de me gusta, y sus vistas tras 1 hora, 24 horas y 7 días, cada una marcada por encima, por debajo o habitual. Lo habitual es el valor central de las 20 publicaciones más recientes de la cuenta, a la misma edad. Consulta [Publicaciones: marcador, crecimiento y mejor hora](user-guide.md#posts-scoreboard-growth-and-best-time).

### ¿Por qué una publicación muestra – en vez de sus vistas tras 1 hora o 24 horas?
La app anota las vistas de cada publicación reciente más o menos cada hora y calcula la cifra entre las dos lecturas que rodean ese momento. Si no estaba en marcha entonces, o la publicación ya era antigua cuando añadiste la cuenta, no hay una lectura lo bastante cercana, así que muestra – y no adivina.

### ¿Por qué no se marca nada como por encima o por debajo?
Una publicación se compara con al menos 5 publicaciones más que tengan una lectura a la misma edad. Hasta que la cuenta tenga tantas, el marcador muestra las cifras sin veredicto. Cambia el 5 en Settings → Goals & reports → Analytics.

### ¿Una publicación sigue creciendo o ya terminó?
Analytics → Posts → **Growth**. Una publicación ha terminado cuando sus últimas 24 horas de lecturas sumaron menos de un 2% a sus vistas. La vista también muestra cuánto tardaron las publicaciones terminadas en llegar al 95% de sus vistas, y una curva para cada una de las más nuevas.

### ¿Qué es la alerta "post is taking off"?
Una publicación de entre 1 hora y 3 días tiene al menos 3 veces las vistas que suelen tener tus publicaciones a la misma edad. Se te avisa una vez por publicación, en el PC y en el teléfono. Desactívala, o desactívala para una cuenta, en Settings → Notifications → **A post is taking off**. Cambia el 3 en Settings → Goals & reports → Analytics → **Posts: taking off means**.

### ¿Cuál es la mejor hora para publicar?
Analytics → Posts → **Best time to post** compara el día de la semana y la hora de publicación con las vistas a las 24 horas. Un mejor día u hora se nombra solo cuando al menos dos tienen 3 publicaciones cada uno; antes dice "not enough posts yet". Muestra lo que ha ido bien hasta ahora, no lo que lo causó.

---

## 12. Clips, reels y exportaciones

### ¿Cómo corto un clip de un live?
Analytics → Host → Broadcasts → elige el live → pulsa **Clip** junto a un momento destacado. El live debe haberse grabado. Fija la entrada y la salida en Settings → Insights & clips.

### ¿Los clips con subtítulos usan lo que dije?
No. En una repetición, **Clip with captions…** graba en el vídeo el chat guardado de ese tramo, hasta diez minutos. La app no tiene voz a texto. Necesita una grabación y ffmpeg.

### ¿Cómo hago un reel de momentos destacados?
Analytics → Host → Broadcasts → elige el live → **Highlight reel**. Corta los mejores momentos en un solo vídeo vertical. Fija su duración y sus subtítulos en Settings → Insights & clips.

### ¿Qué puedo exportar de un live?
Analytics → Host → Broadcasts → **Export**: el informe del broadcast (HTML), una lista de capítulos, marcadores de momentos destacados (CSV), marcadores de DaVinci Resolve (EDL), el chat como subtítulos (SRT) y el chat y los regalos (CSV).

### ¿Cómo exporto una lista?
Haz clic derecho en cualquier lista o tabla de la app y elige **Export this list (CSV)**. Se guarda toda la lista, incluidas las filas tras "Show more". **Copy this list** la pone en el portapapeles, lista para pegar en una hoja de cálculo. Top gifters, Ranking, People y las tablas de Whole live también tienen un botón **Export**.

### ¿Cómo exporto el chat y los regalos de una repetición?
En Replay, haz clic derecho en la lista de Chat o en la de Gifts → **Export this list (CSV)**. Cada fila tiene el tiempo dentro del live, la fecha y hora, quién, qué y los diamantes. La lista de Chat exporta lo que muestran su filtro y su búsqueda.

### ¿Adónde van las exportaciones?
La carpeta `Exports` de tu carpeta de datos. La app abre la carpeta cuando termina una exportación.

---

## 13. Moverse por la app

### ¿Qué hace el clic derecho?
| Clic derecho en | Obtienes |
|---|---|
| Una cuenta | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Una persona | View profile, open in web browser, copy username, Gifter profile, supporter history, sus comentarios y regalos, start watching |
| Un live pasado | Replay, numbers, gifts, people, own window, exports, show the recording |
| Una grabación | Play with chat and gifts, tu reproductor de vídeo, show in folder, send to phone, keep for ever, delete |
| Una entrada de actividad | Replay that moment, los regalos y las personas del live, open the post or file, más la persona y la cuenta |
| Una publicación o grabación | Open, save, download, show in folder |

### ¿Qué son la flecha y los tres puntos al final de una fila?
La flecha abre la fila: reproduce la grabación, abre el live o salta a ese momento. Doble clic e Intro hacen lo mismo. Los tres puntos abren el menú de la fila, el mismo que abre un clic derecho. Un solo clic solo selecciona la fila. En las listas de chat y de regalos de Replay, un solo clic salta a ese momento.

### ¿Cuáles son los atajos de teclado?
| Teclas | Hace |
|---|---|
| Ctrl+K | Saltar a cualquier cosa |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (el menú desde arriba) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (también un botón en la página About) |
| F5 | Comprobar todas las cuentas ahora |
| Ctrl+M | Marcar este momento de un live |
| Space, Left, Right | En Replay: reproducir o pausar, atrasar o adelantar 10 segundos |
| Ctrl+W | Ocultar la ventana |
| Esc | Cerrar una ventana de Replay o de perfil |

### ¿Qué hay en el menú de la bandeja?
Haz clic derecho en el icono de la bandeja para: abrir la app, quién está en directo, publicaciones recientes, comprobar todo ahora, pausar la vigilancia, no molestar, abrir descargas, ajustes, idioma y salir.

### Una lista se detiene en 100 personas. ¿Cómo veo el resto?
Pulsa **Show more** bajo la lista para ver las 100 siguientes.

### ¿Cómo ordeno una lista?
Haz clic en el título de una columna. Haz clic otra vez para invertir, y una tercera vez para el orden original. Se ordena toda la lista, incluidas las filas tras "Show more".

### ¿Cómo hago más ancha una columna o un panel?
Arrastra el borde del título de una columna; haz doble clic para ajustarla. Arrastra el hueco entre dos paneles (la lista y lo que abre) para cambiar su tamaño; la app recuerda dónde lo dejaste.

### ¿Cómo veo qué hay detrás de una cifra?
Haz clic derecho en la fila → **Details**. En una persona: cada regalo, comentario y seguimiento suyo en el live o lives a la vista. En un tipo de regalo: quién lo envió. En una banda de tamaño de regalo, un momento destacado o una batalla: todo lo que hay dentro. Haz doble clic en una fila de Details para reproducir ese momento.

---

## 14. Almacenamiento, limpieza y privacidad

### ¿Dónde están mis archivos?
About → Locations lista cada carpeta. La carpeta de datos por defecto es `%LOCALAPPDATA%\TTHostKit\Data`; cámbiala en Settings → Storage. Los ajustes están en `%APPDATA%\TTHostKit\settings.json`.

### ¿Cómo libero espacio?
1. Abre About → **Manage data** (o Ctrl+K y escribe "manage").
2. Marca un tipo de dato y di qué antigüedad puede llegar a tener. También puedes limitar el espacio que ocupan las grabaciones.
3. Lee **Would be removed**, luego pulsa **Clean up now**.

Los archivos van a la Papelera de reciclaje. Los archivos temporales, los registros y las entradas de la base de datos se borran para siempre. Los archivos que se están escribiendo nunca se tocan.

### ¿Cómo limpio automáticamente?
En **Manage data**, fija las reglas, pulsa **Save these rules** y activa **Automatic clean-up**. Está desactivado hasta que lo actives, y quita solo lo que dicen tus reglas guardadas.

### ¿Cómo limpio solo una cuenta?
En Manage data, elige la cuenta bajo **Apply to**.

### ¿Cómo borro los chats guardados?
Abre la cuenta → **Chat logs**, selecciona uno o varios y pulsa Delete, o usa el menú para quitar los antiguos o todos. Van a la Papelera de reciclaje. Quitar el chat de un live lo quita de Replay, Search y Analytics.

### Un espectador me pidió que quite sus datos. ¿Cómo lo hago?
1. Haz clic derecho en él en cualquier lista (chat, regaladores, seguidores, seguidos, invitados, resultados de búsqueda), o pulsa los tres puntos de su fila, y elige **Erase this person's data…**.
2. Lee lo que la app guarda de esa persona: sus líneas de chat y regalos, su puesto en listas de invitados y clasificaciones, su entrada en la lista de seguidores, tu nota sobre ella con sus versiones anteriores, su imagen guardada.
3. Pulsa **Erase**.

Se borra para siempre, no va a la Papelera de reciclaje. Las líneas de todos los demás quedan exactamente como estaban. Si el cuadro dice que un live sigue en marcha, borra otra vez cuando ese live termine: el chat de un live en marcha no se toca.

**Do not store this person again** viene marcado por ti. Con esto la app la deja fuera de todo live, lista y alerta posteriores. Para reconocerla guarda una marca codificada de su ID de TikTok, no su nombre. Sigue apareciendo en el visor del live mientras dura; no se guarda nada de ello.

### ¿Qué se queda cuando borro a una persona?
1. Grabaciones, clips, capturas y tarjetas. De un vídeo o una imagen no se puede quitar a una sola persona; borra el archivo si la muestra.
2. Los archivos que exportaste. El cuadro te dice cuántos archivos de `Exports` la nombran.
3. Lo que otras personas escribieron sobre ella en el chat.
4. Los totales de un live, como sus diamantes y comentarios. Son simples números.
5. Todo lo ya enviado: un informe, una alerta de Discord o Telegram, un archivo hecho para otro PC.

Las copias de la base de datos en `Backups` también se limpian: las diarias y las que se guardaron al importar un archivo de otro PC (con "before-import" o "replaced" en su nombre).

Una persona se encuentra por su ID de TikTok, así que nunca se toca a otra con el mismo nombre visible. Una cuenta que vigilas no se borra así: en su lugar [quita la cuenta](#how-do-i-stop-watching-an-account).

### ¿Cómo vuelvo a guardar a una persona borrada?
Haz clic derecho en ella (en el visor de un live en el que esté) y elige **Store this person's data again…**. Lo que se borró no vuelve.

### ¿Qué se guarda de cada live?
Cada comentario, regalo, seguimiento y compartición; los me gusta por persona; los cambios de invitados; las puntuaciones de batallas y juegos; la clasificación de TikTok; el número de espectadores a lo largo del tiempo; y todos los vistos en la sala. Las personas que entran una a una no se guardan salvo que actives Settings → Live → **Log viewer joins**.

### ¿Sale algo de mi PC?
Solo esto:

1. peticiones a TikTok;
2. el nombre de usuario de un live al que se une, al servicio de firma (Euler Stream) que usa la biblioteca de chat en directo para abrir el chat;
3. peticiones a GitHub para comprobar actualizaciones, y al índice de paquetes de Python cuando se actualizan la app o sus herramientas de descarga;
4. alertas que eliges enviar a ntfy;
5. alertas que eliges enviar a tu propio canal de Discord o chat de Telegram. Ambos están desactivados hasta que los configures.

No hay telemetría. La app del teléfono la sirve tu propio PC a tu propia red y no envía nada a internet. Un informe, una lista de agradecimientos o un archivo para otro PC sale solo cuando lo envías tú. La [página de privacidad](https://tthostkit.github.io/privacy.html) tiene la declaración completa.

### ¿Cómo muevo todo a un PC nuevo?
Settings → Storage → Move to another PC. Haz un archivo en el PC viejo, cópialo, impórtalo en el nuevo y reinicia. Copia una vez; no es una sincronización.

### ¿Importar se mezcla con lo que hay en el PC?
No. Sustituye las cuentas, los lives, las publicaciones, la actividad y las personas de allí, tras guardar una copia de la base de datos antigua en Backups. Las grabaciones, los archivos de chat y las publicaciones que ya había nunca se borran ni se sobrescriben.

### ¿Qué hay dentro del archivo que muevo, y es privado?
La base de datos, tus ajustes, las imágenes de las cuentas vigiladas y lo que marcaste: chat, publicaciones, grabaciones. Es un archivo zip normal sin contraseña, y contiene nombres, comentarios y regalos de otras personas y tus notas sobre espectadores. Mantenlo privado y bórralo después de la mudanza. Tu clave de vinculación del teléfono, los ajustes de la app del teléfono y la lista de personas que pueden conectarse nunca van en él; las claves de alertas solo si las marcas. Importar un archivo deja las vinculaciones de teléfono de ese PC como estaban.

---

## 15. Actualizaciones

### ¿Cómo actualizo la app?
About → **Check for updates**, luego **Install update**. Tus datos y ajustes se conservan. La app también puede comprobar por sí misma: Settings → Updates.

### ¿Cómo sé que una actualización es la auténtica?
La app lo comprueba por ti. La lista de sumas de comprobación de cada versión está firmada con la clave del proyecto; la app rechaza una actualización cuya lista no esté firmada con ella, y luego comprueba la descarga con la lista. Si falla cualquiera de las dos comprobaciones, no se instala nada. Esto empieza con la versión 2.2.0: las versiones anteriores comprueban solo la suma. El archivo instalador que descargas tú mismo no lo comprueba nada; puedes compararlo a mano con `SHA256SUMS.txt`. Consulta [Actualizar](updating.md).

### ¿Cómo actualizo las herramientas de descarga?
About → **Update download tools**. Esto arregla la mayoría de los problemas que aparecen cuando TikTok cambia su sitio.

### La instalé desde Microsoft Store. ¿Cómo se actualiza?
Por la Store, como cualquier app de la Store. En la copia de la Store, la comprobación de actualizaciones de la propia app y sus actualizaciones de las herramientas de descarga (yt-dlp, gallery-dl) están desactivadas, y About dice **Updates come from the Microsoft Store**: las normas de la Store no dejan que una app descargue código nuevo, y los archivos de una app de la Store no se pueden cambiar. Las nuevas herramientas de descarga llegan con cada actualización de la Store.

### ¿Puedo cambiar entre la copia de la Store y la copia de este sitio web?
Sí. Ambas guardan ajustes, grabaciones y estadísticas en las mismas carpetas, así que cualquiera encuentra lo que guardó la otra. Quitar la copia de la Store no las borra. La copia de la Store está firmada por Microsoft, así que Windows no muestra el aviso azul al instalarla.

### ¿Cómo veo qué cambió?
Lee el [registro de cambios](../CHANGELOG.md) o la [página de versiones](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Cuando algo falla

### ¿Cómo compruebo que todo funciona?
About → **Test with TikTok**. Comprueba cada cuenta, se conecta a un live si hay uno en marcha y graba un rato corto. Necesita que se pueda llegar a TikTok.

### La barra lateral dice Offline. ¿Qué hago?
No se puede llegar a TikTok. Conecta tu VPN o revisa tu proxy. La app reintenta sola y sigue cuando TikTok responde.

### Dice que TikTok limita las comprobaciones. ¿Qué significa?
TikTok responde sin datos por ahora, normalmente porque llegaron demasiadas peticiones desde tu conexión. La app deja descansar esas comprobaciones, más tiempo cada vez, y vuelve a intentarlo sola. Los lives, el chat y la grabación suelen seguir funcionando. Subir los tiempos de comprobación en Settings → Monitoring ayuda.

### Un invitado aparece como un número. ¿Por qué?
TikTok envía a los invitados como ids de usuario. El nombre se rellena cuando chatean, dan me gusta o puntúan, y se recuerda para lives posteriores.

### ¿Dónde veo qué está haciendo la app?
About → **Open logs**, o **Ctrl+Shift+G** desde cualquier sitio. Los archivos están en `Logs` en tu carpeta de datos; **Open log folder** en About la abre.

### ¿Cómo restablezco mis ajustes?
Cierra la app, cambia el nombre de `%APPDATA%\TTHostKit\settings.json` y vuelve a iniciar la app. Tus datos no se tocan.

### ¿Dónde informo de un problema?
[Abre una incidencia](https://github.com/tthostkit/tthostkit/issues/new/choose) con la versión de About, lo que hiciste, lo que pasó y las últimas líneas del registro. Quita los nombres de usuario que no quieras hacer públicos. Hay más soluciones en [Solución de problemas](troubleshooting.md).

---

## 17. Sobre la app

### ¿Puede vigilar cuentas privadas?
No. Una cuenta privada se informa como privada, y no se puede leer nada de ella.

### ¿La cifra de dinero es exacta?
No. Multiplica los diamantes por el valor que fijes, como estimación. El pago de TikTok a un creador es distinto.

### ¿Las cifras cubren todo un live?
Cubren lo que la app vio mientras estuvo conectada. Todo lo anterior a su entrada, o durante una desconexión, falta.

### ¿Está afiliada a TikTok?
No. Es una herramienta independiente. Úsala con responsabilidad y respeta los derechos y la privacidad de los creadores.

---

## 18. Capturar y compartir

### ¿Cómo hago una captura de pantalla de la app?
Pulsa **Ctrl+Shift+S** en cualquier ventana de la app, o haz clic en **Capture** al final de la barra lateral → **Screenshot**. La ventana en primer plano se guarda como PNG en `Screenshots/<account>` y se copia al portapapeles.

### ¿Cómo grabo la app con sonido?
Pulsa **Ctrl+Shift+R**, o Capture → **Record**. Aparece una pequeña insignia roja con un temporizador y un botón de parar sobre la barra de título; no sale en la grabación. Pulsa el atajo otra vez o el botón de parar para terminar. El MP4 se guarda junto a las capturas. El sonido es lo que reproduce el PC; desactívalo con Capture → **Record sound**.

### ¿Cómo grabo con la forma de TikTok?
Capture → **Recording shape** → 9:16. Para una imagen que llene el encuadre, activa antes **Presentation mode**.

### ¿Qué es el modo presentación?
Capture → **Presentation mode**, o **Ctrl+Shift+P**. La barra lateral desaparece, el texto se hace más grande y la ventana pasa a 9:16, así que una grabación ya tiene la forma de TikTok y se lee en un teléfono. **Esc** sale de él.

### ¿Cómo capturo solo un panel?
Haz clic derecho en cualquier tablero (Top gifters, un gráfico, el scorecard) → **Save as image** o **Record this**. Nada más de la pantalla sale en el resultado.

### ¿Cómo hago una tarjeta de agradecimiento para mis mejores regaladores?
Analytics → Host → Broadcasts → elige el live → **Export** → **Share card** → **Top gifters card**. La imagen se guarda, se muestra en una vista previa y se copia al portapapeles junto con un texto redactado. Los regaladores aparecen con sus fotos de perfil.

### ¿Qué otras tarjetas hay?
**Battle result**, **Live recap** y **Milestone** (un hito de seguidores, o un nuevo récord de pico de espectadores). **Animated card** hace vídeos cortos: una carrera de clasificación, una cuenta de diamantes y una repetición del marcador de una batalla.

### ¿Cómo obtengo todo lo de una publicación de una vez?
Export → **End-of-live pack**. Una carpeta con la tarjeta de resumen, la tarjeta de mejores regaladores, los textos y, cuando el live se grabó, el reel de momentos destacados.

### ¿Cómo cambio el tamaño de las tarjetas?
Settings → Capture → **Card size**: 9:16 para TikTok, Reels y Shorts, 1:1 para una publicación de feed, 16:9 para YouTube.

### ¿Cómo pongo mis colores y mi crédito en todo?
Settings → Capture → **Brand kit**: dos colores, el crédito de tu editor y los hashtags para los textos. Cada cuenta puede tener el suyo (Accounts → la cuenta → sus propios ajustes). Las capturas, las imágenes de paneles y las grabaciones de ese host llevan una franja fina con la imagen del host, su nombre de usuario y tu crédito.

### ¿Qué es la guía de zona segura de TikTok?
Marca dónde están los botones y el texto de TikTok en un vídeo vertical. Actívala desde el menú Capture o en la vista previa de una tarjeta. Es solo una guía y nunca sale en un archivo guardado. Las zonas son aproximadas: TikTok no publica cifras exactas.

### ¿Cómo guardo el momento que acaba de pasar en un live?
Pulsa **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Corta los últimos 30 segundos de la grabación que ya está en marcha y los pone en `Clips/<account>`. El live debe estar grabándose; la app lo dice cuando no es así. La duración está en Settings → Capture.

### ¿De dónde salen las imágenes de los regaladores?
La app guarda la imagen de cada regalador cuando llega su regalo. Para los lives guardados antes de la versión 1.9.0 intenta usar el enlace de TikTok de aquel momento; esos enlaces caducan tras unos días, así que los regaladores más antiguos pueden mostrar una inicial.

---

## 19. Analíticas e informes

### ¿Cómo está organizada la página Analytics?
Seis lentes en la parte superior: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** y **Reports**, cada una con sus propias vistas debajo. Cada vista tiene la misma forma: la pregunta, la respuesta en una o dos frases, las cifras principales, un gráfico y luego las tablas.

### ¿Por dónde empiezo en Analytics?
Elige una lente. Se abre en un **Summary**: las respuestas principales de esa lente, un gráfico y cada vista listada con lo que dice. Pulsa **See more** o **Open** para leer una vista completa.

### Faltan algunos botones de Analytics en una ventana pequeña. ¿Adónde fueron?
A **More** al final de la barra (comparar, el valor de un diamante, Goal), las pestañas a **More views** al final de la fila de pestañas, y las lentes a **More lenses**. No se quita nada: ensancha la ventana y vuelven a la fila.

### ¿Cómo miro un periodo, o comparo dos?
Elige el periodo junto a las lentes (todo el tiempo, los últimos 7, 30 o 90 días, este mes, el mes pasado, este año, o **Custom dates…** para dos fechas cualesquiera). **Compared with the period before** añade el cambio de cada cifra frente al periodo justo anterior. Cada vista de la página sigue ambos.

### ¿Cómo veo los regalos de un periodo, de una cuenta o de todas?
Analytics → Gifters → **Over time**. Elige el periodo en la barra. Obtienes diamantes, valor, regalos y regaladores por día, semana o mes (**Steps** cambia el corte), el mejor regalador de cada paso y quién dio a lo largo del periodo. **All accounts together** suma todas las cuentas, y las dos tablas del final ponen lado a lado cada cuenta que has añadido. Cuenta los regalos que la app vio mientras estuvo conectada a cada live.

### ¿Cómo fijo lo que vale un diamante?
Haz clic en el botón de valor del diamante en la barra de Analytics (en una ventana estrecha está bajo **More**). Fija el valor y el símbolo de la moneda, para todas las cuentas o solo para la que se muestra. Los mismos dos están en Settings → Insights & clips. Cada cifra de dinero de la app los usa. Es una estimación: el pago real de TikTok varía.

### ¿Cómo fijo una meta mensual?
Analytics → **Goal**. Fija diamantes y nuevos seguidores del mes. Overview → **Goals** muestra entonces dónde vas, dónde terminará el mes a este ritmo y cuántos lives más hacen falta.

### ¿A quién debería intentar recuperar?
Analytics → Gifters → **Win back**: regaladores habituales que se han perdido los tres últimos lives o más, ordenados por lo que solían dar. **Lifecycle** muestra cuánto tiempo se quedan los regaladores y cuándo suelen dejarlo.

### ¿Cuándo llegan los regalos y cuánto valen las batallas?
Gifters → **Gift timing** muestra la mejor parte de un live y cuánto llegó durante batallas o con un invitado en pantalla. Host → **Battles** compara los diamantes por minuto dentro y fuera de batallas, por oponente, y lista a los regaladores que dan solo en batallas.

### ¿Mi audiencia se está formando o se está yendo?
Audience → **Loyalty**: de las personas vistas por primera vez en una semana, cuántas volvieron las semanas siguientes. **Funnel** muestra cuántos espectadores chatean, siguen y regalan. **New followers** muestra cuántas personas que siguieron volvieron.

### ¿Qué debería repetir y cuánto debería durar mi live?
Host → **What to repeat** clasifica tus lives por día, hora del día, duración, y si hubo batalla o invitado. **Length** muestra dónde caen los diamantes por minuto.

### ¿De qué habla la gente en el chat?
Host → **Chat topics**: las palabras más usadas (por al menos dos personas) y las preguntas hechas, con lo que sube frente al periodo anterior.

### ¿Cómo comparo varios hosts?
Reports → **Hosts side by side**: una fila por host vigilado con las mismas medidas, cada uno con su propio valor del diamante.

### ¿Cómo consigo un informe para enviar?
Para un periodo: Reports → **Make the report** abre un informe de una página de la cuenta y el periodo de la barra; **Save as PDF** lo guarda como PDF. Un informe mensual también se hace solo a principios de cada mes (Settings → Goals & reports). Para un live, consulta [¿Cómo envío al host un informe de un live?](#how-do-i-send-the-host-a-report-of-one-live)

### ¿Qué son las alertas sobre lives inusuales?
Tras un live la app te dice si fue un récord, muy por debajo de lo habitual, o si hizo volver a un gran regalador tras una pausa. Elige cuáles recibes en Settings → Notifications.

### ¿Hasta cuándo llegan hacia atrás, y qué se pierden?
Cubren cada live guardado del periodo. Las cifras cubren solo lo que la app vio mientras estaba conectada. Loyalty y New followers necesitan lives de al menos dos semanas distintas antes de decir algo.

### ¿Cómo agradezco a quienes regalaron en mi último live?
Analytics → Gifters → **Thank-you list**. Lista a los que más dieron, los que dieron por primera vez, los que volvieron y los nuevos seguidores del live más reciente, con tres botones **Copy**: un texto corto para un pie de foto, uno más largo para un comentario fijado y solo los @usuarios. **Supporters to thank**, en el Dashboard, también tiene una copia rápida. La app no publica nada; lo pegas tú.

### ¿Cuánto gané cada mes?
Analytics → Reports → **Income by month**: lives, horas, diamantes y su valor estimado de cada mes, con la parte de la plataforma y la comisión de la agencia si take-home está activado. Guárdalo como hoja de cálculo o como página para imprimir. Es una estimación a partir de los regalos que vio la app, no el pago de TikTok; la última columna cuenta los lives que la app vio solo en parte.

### ¿Puedo traer mis cifras de TikTok Studio?
Sí, desde un archivo. Descarga un CSV o XLSX de las páginas de analíticas de TikTok Studio, luego Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Revisa la vista previa: la app se escribió sin una muestra de los archivos de TikTok, así que muestra cada columna y pregunta qué es cada una antes de guardar nada. Las cifras importadas se marcan como importadas, y **Remove imported numbers…** las quita otra vez. Consulta la [guía](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Ayudas en directo y herramientas para hosts

### ¿Por qué no se sincronizan los seguidores de una cuenta, y cómo veo qué está haciendo?
Abre la cuenta → Followers. La línea bajo el recuento dice qué ocurre: leyendo ahora (con un indicador giratorio, un recuento en marcha y una barra de progreso), cuándo toca la siguiente lectura, o por qué espera (no se puede llegar a TikTok, TikTok limita las lecturas de listas, la vigilancia está en pausa, la lista está desactivada o es privada). Las listas se vuelven a leer una vez al día por defecto; **Sync** lee ahora. La barra lateral y la cabecera de la cuenta muestran lo mismo mientras se hace cualquier comprobación.

### ¿Cómo recibo un aviso cuando la sala se está vaciando?
El panel **Alerts** del co-pilot avisa cuando los espectadores o el ritmo del chat caen en una proporción fijada dentro de un tiempo fijado. Settings → Live helpers → Drop alerts fija la proporción, el tiempo, el periodo de calma tras un aviso, y si vigilar espectadores, chat o ambos.

### ¿Cómo sé cuándo llega un gran seguidor?
El co-pilot lo dice una vez cuando alguien de los segmentos que elegiste entra o habla por primera vez, con un sonido opcional. Settings → Live helpers → Supporter arrives. TikTok no envía todas las entradas en una sala grande, así que una llegada puede aparecer en su primer comentario o regalo.

### ¿Qué es la línea bajo la barra de batalla?
La diferencia, la rapidez con que puntúa cada lado y lo que necesitas por minuto para igualar. Los segundos finales se resaltan. Settings → Live helpers → Battles fija la duración de esa ventana.

### ¿Qué obtengo después de cada live?
Un resumen: los mejores momentos, las mayores caídas de espectadores, cualquier novedad entre tus mejores regaladores y hasta cinco sugerencias. Se guarda en Exports y aparece en Activity. Settings → Live helpers → After a live.

### ¿Cómo pongo una barra de meta, una clasificación o los últimos regalos en OBS?
Settings → Live helpers → **Overlays for OBS**, luego reinicia la app. Abre `http://127.0.0.1:8765/` para ver las direcciones (barra de meta, clasificación, últimos regalos, encuesta y ganador) y añade una como fuente de navegador. Funcionan solo en este PC y usan los colores de tu marca.

### ¿Cómo veo lo que me queda tras la plataforma y mi agencia?
Settings → Goals & reports → Take-home: fija la parte de la plataforma y la comisión de la agencia. Analytics → Overview muestra entonces el take-home junto al valor estimado.

### ¿Puede subir sola la meta del live?
Sí. Settings → Goals & reports → "Raise the live goal when it is reached", con el paso y un límite opcional.

### ¿Cómo escribo a un seguidor que se ha callado?
Haz clic derecho en él → **Copy a message for them**. Tu propia plantilla se rellena y se copia; pégala donde quieras enviarla. La app no envía nada.

### ¿Las publicaciones impulsan el siguiente live, y qué intervalo funciona mejor?
Analytics → Posts → **Posts and lives** compara el live posterior a cada publicación con lo habitual, y muestra qué intervalo entre publicar y salir en directo ha ido mejor, con cuántas publicaciones se apoya.

### ¿Cómo me comparo con otro host?
Analytics → Reports → **Rival**. Elige al rival en Settings → Goals & reports, o déjalo vacío para el host vigilado con el que compartes más espectadores. También lista a sus regaladores que nunca se han visto en tus lives.

### ¿Qué es la previsión?
Analytics → Overview → **Forecast** estima los diamantes de las horas en que planeas salir en directo, a partir de tus lives recientes, con un rango probable. Es una estimación, no una promesa.

### ¿Cómo oculto el spam y marco palabras en el co-pilot?
Settings → Live helpers → Spam and warn words. Un mensaje repetido demasiadas veces se deja fuera de las listas. "My warn words" es tu propia lista; no dice nada de las normas de TikTok.

### ¿Qué es la vista de moderador?
El co-pilot sin cifras de dinero, para quien ayuda en la sala. También puedes elegir qué paneles muestra.

### ¿Puede la app leer los regalos en voz alta mientras estoy en directo?
Sí, mientras el co-pilot esté abierto para ese live. Haz clic en el botón del altavoz del co-pilot. Elige qué se dice y el regalo más pequeño que merece una línea. Se oye solo en tu PC; no se envía nada al live. Cierra el co-pilot y se detiene. Un PC sin voz instalada reproduce sonidos cortos en su lugar.

### ¿Cómo hago un sorteo justo?
Co-pilot → Giveaway. Fija la regla, léela en voz alta y pulsa Draw. El ganador lo elige la fuente aleatoria segura del ordenador. "Copy proof" da la hora, la regla, cuántos participaron y el ganador. Un nuevo sorteo se registra como nuevo sorteo.

### ¿Puede la app publicar una encuesta o un ganador en el chat?
No. La app solo lee un live. La pestaña Poll muestra una línea para decir en voz alta, y luego cuenta un voto por persona desde el chat, mientras el co-pilot esté abierto con la encuesta en marcha.

### ¿Cómo recibo un recordatorio antes de un live que planeé?
Menú del co-pilot → **Before you go live…**, o el botón **Before you go live** de la página Live de la cuenta → Weekly plan. Añade tus franjas. La alerta llega 15 minutos antes; cámbialo junto a "Remind me". Llega solo mientras la app está en marcha.

### ¿Pueden otras herramientas reaccionar a los regalos grandes?
Settings → Live helpers → Gift-tier triggers. Se escribe una línea en `Triggers/events.jsonl` en la carpeta de datos cuando un regalo llega a un nivel, y se envía a `/api/events` cuando los overlays están activados. Solo en este PC.

---

## 21. Trabajar en equipo

### ¿Cómo dejo que un ayudante use la app del teléfono?
Settings → Phone app → **People who can connect**. Escribe su nombre, elige **Full access** o **View only** y pulsa **Add a person**. Se muestran un enlace y un código una sola vez: ellos escanean el código, o tú les envías el enlace. Deben estar en la misma red que el PC. No des a nadie tu propio código. Consulta [Compártela con ayudantes](phone.md#share-it-with-helpers-a-link-for-each-person).

### ¿Qué puede ver un ayudante de solo lectura?
Todo lo que ve una persona con acceso total: lives, chat, regalos, seguidores, grabaciones, analíticas y notas de traspaso. View only limita lo que una persona puede cambiar, no lo que puede ver. No pueden pausar, grabar, añadir una cuenta ni, salvo que lo permitas, escribir notas.

### ¿Quién puede leer mis notas sobre espectadores?
Solo tú, en el PC, hasta que actives Settings → Phone app → **Show notes about viewers in the phone app**. Está desactivado por defecto. Una vez activado, todos los vinculados con la app del teléfono pueden leerlas, y quienes tienen acceso total pueden escribirlas. Las notas de traspaso de una cuenta son distintas: todos los vinculados pueden leerlas siempre.

### ¿Cómo detengo a un ayudante?
Settings → Phone app → People who can connect → la papelera junto a su nombre. Su enlace deja de funcionar y un teléfono que tenga abierto se corta en segundos. Nadie más se ve afectado. **New link** le da un enlace nuevo y termina el anterior.

### ¿Cómo envío al host un informe de un live?
Abre el live pasado y pulsa **Report** (o Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML da un archivo que se abre en cualquier navegador y se imprime a PDF; Copy text da lo mismo para una app de chat. Nombra a espectadores y sus regalos, así que envíalo solo a quienes deban verlo.

### ¿Pueden las alertas ir al Discord o Telegram de mi equipo?
Sí, con tu propio webhook de Discord o bot de Telegram: Settings → Notifications → Alerts for a team. Pega un enlace de webhook de Discord, o un token de bot de Telegram y un ID de chat, actívalo y envía una prueba. Elige qué alertas van allí en la tabla Events.

### ¿Qué envía una alerta de Discord o Telegram, y quién la ve?
Solo el texto de las alertas que marcaste: la cuenta, qué pasó y a veces el nombre o las palabras de un espectador. Va a Discord o Telegram, y todos los de ese canal o chat pueden leerla. No se envía nada mientras el canal está desactivado.

### ¿Es seguro en la app mi enlace de webhook de Discord o mi token de bot de Telegram?
Se guarda en el archivo de ajustes de este PC, se escribe oculto y nunca se escribe en el registro. La app lo envía solo a las direcciones propias de Discord y Telegram. Trátalo como una contraseña; si se filtra, borra el webhook o revoca el token.

### ¿En qué debería ponerse de acuerdo un equipo?
Quién puede ver los nombres y regalos de los espectadores, adónde se envían los informes y las alertas, y quién borra los archivos tras usarlos. Hay una lista corta en [Privacidad cuando un equipo la usa](phone.md#part-3-privacy-when-a-team-uses-it).
