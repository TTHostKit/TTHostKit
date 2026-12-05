# Guía de usuario

Todas las páginas de TT HostKit, de arriba abajo del menú. Para respuestas tarea por tarea ("¿cómo hago…?") consulta las [preguntas frecuentes](faq.md).

## Contenido

1. [Moverse por la app](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [El copiloto del live y las herramientas para un live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Capturar y compartir](#capture-and-share)
12. [Settings](#settings)
13. [La app del teléfono](#the-phone-app)
14. [Trabajar en equipo](#working-with-a-team)
15. [About y Logs](#about-and-logs)
16. [Gestión de datos](#data-management)
17. [Icono de la bandeja](#tray-icon)
18. [Atajos de teclado](#keyboard-shortcuts)
19. [Iniciar sesión en TikTok (opcional)](#signing-in-to-tiktok-optional)
20. [Qué cubren y qué no cubren las cifras](#what-the-numbers-do-and-do-not-cover)
21. [Datos de otras personas](#other-peoples-data)

## Getting around

### The menu

El menú de la izquierda tiene dos grupos. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings y About. Encima, **Jump to…** encuentra cualquier cosa al escribir.

Abajo en la barra lateral, una tarjeta dice qué está haciendo la app (Watching, Someone is live, Recording, Paused, Offline o Do not disturb) y cuántas cuentas están en directo y se están grabando. Debajo hay cuatro botones:

| Button | What it does |
|---|---|
| **Pause** / **Resume** | Detiene y reanuda todas las comprobaciones |
| **Capture** | Abre el menú Capture: captura de pantalla, grabación, modo presentación |
| **Quiet** | No molestar: las comprobaciones siguen, las alertas se detienen |
| **Light** / **Dark** | Cambia el tema |

La chincheta de la parte superior de la barra lateral la mantiene abierta o deja que se reduzca a iconos; reducida, se abre sola cuando le acercas el puntero.

Puedes quitar del menú las partes que nunca usas: consulta [Show these areas](#show-these-areas).

**Menú a la izquierda o a la derecha.** El botón junto a la chincheta, arriba en el menú, lo pasa al otro lado. La misma opción está en Settings → General → **Sidebar side**: Left, Right o Follow the language (a la derecha para el árabe y el urdu, a la izquierda para todos los demás idiomas). Cambia al instante, sin reiniciar.

### Back and Forward

*Cambiado en la 2.3.1 (5 de diciembre de 2026): la fila de páginas anteriores ya no está; haz clic derecho en **Back** para ver las páginas recientes. Mientras hay una cuenta elegida, el inicio de la barra lo indica ("Showing @… only") con **Show all accounts**. El ajuste de la barra Back y Forward ahora solo oculta Back y Forward: el interruptor de cuenta siempre se queda.*

Una barra en la parte superior de cada página muestra de dónde vienes: las últimas páginas y, en negrita, la página que estás viendo. Haz clic en una página anterior para volver directamente a ella. **Back** y la flecha de avance están arriba a la derecha. Cada página vuelve como la dejaste: la misma cuenta, la misma pestaña y el mismo punto de la página. **Alt+Left** y **Alt+Right**, y los botones laterales de atrás y adelante de un ratón, hacen lo mismo (en Browse esos botones van atrás y adelante en la página web). Settings → General → **Back and Forward bar** oculta la barra; las teclas y los botones del ratón siguen funcionando.

### One account, or all of them

*Cambiado el 5 de diciembre de 2026, después de la 2.3.0: Activity, Recordings, Search y Analytics ya no tienen su propio cuadro de cuenta; el interruptor de arriba es el único. Mientras indique All accounts, Analytics nombra junto a su título la cuenta que muestra.*

El **account switch** de la parte superior de cada página, junto a Back, indica de quién muestra las cifras la app: **All accounts** o una sola cuenta. Elige una y todas las páginas la siguen: las tarjetas y los contadores del Dashboard, Activity, Recordings, Search, la lista de la página Live y Analytics. El interruptor aparece resaltado mientras hay una cuenta elegida, y la **✕** que tiene al lado vuelve a todas las cuentas. Elegir una cuenta en el cuadro de cuenta de Activity, Recordings, Search o Analytics también cambia el interruptor. La página Accounts conserva su lista completa y muestra la cuenta elegida. Las alertas siguen llegando de todas las cuentas. La elección se recuerda al cerrar la app.

### Four habits that work everywhere

1. **La flecha y los tres puntos.** En una tabla, cada fila tiene al final una flecha que la abre y tres puntos que abren su menú. Doble clic y Enter también la abren. Un solo clic solo selecciona la fila.
2. **Clic derecho.** Cada cuenta, persona, live pasado y entrada de actividad tiene un menú con todas las formas de llegar a ella. Es el mismo menú que abren los tres puntos.
3. **Ctrl+K.** "Jump to…" encuentra cualquier cuenta, espectador, seguidor, página o acción mientras escribes.
4. **Pasar el puntero.** Cada botón y cada ajuste tiene una pista de una línea.

![Ir a cualquier cosa](images/dark_jump.png)

### Lists and tables

Las listas largas muestran 100 filas a la vez, con **Show more** debajo. Las páginas se reorganizan para ajustarse a una ventana pequeña: las filas de botones pasan a la línea siguiente y los paneles en paralelo se apilan.

**Las personas tienen su foto** junto al nombre en todas las tablas, o su inicial cuando no se ha guardado ninguna foto. Las palabras que clasifican una fila, como "regular", "rising", "finished" o "above", se dibujan como pequeñas etiquetas de color. Un guion (–) significa que la app no tiene cifra, no que sea cero.

**Exporta cualquier lista.** Haz clic derecho en cualquier lista o tabla y elige **Export this list (CSV)** o **Copy this list**. Se guarda la lista entera, no solo las filas visibles, en la carpeta `Exports`. Muchas listas también tienen un botón **Export**.

**El color dice cómo está una cifra.** Una cifra que lleva un veredicto se dibuja en su color, y la palabra siempre queda a su lado: verde para por encima de lo habitual, una subida ("+12%") o una publicación que despega; rojo para por debajo de lo habitual o una bajada ("−8%"). Las tarjetas de cifras del Dashboard y de Analytics también tienen borde y número de color: en el Dashboard, rojo cuando una cuenta está en directo o no se puede comprobar una cuenta, ámbar cuando otra cosa necesita tu atención, verde cuando todo va bien y se hicieron grabaciones; en Analytics, verde o rojo según el cambio respecto al periodo anterior.

**Solo filas enteras.** Una fila que no cabe entera en el borde superior o inferior de una tabla o lista no se dibuja hasta que cabe, y la rueda del ratón se detiene en el borde de una fila. Una tabla más ancha que su panel se desplaza hacia los lados, y al apuntar a una celda con el texto cortado se muestra el texto completo.

**Ordenar y dar tamaño.** Haz clic en el encabezado de una columna para ordenar toda la lista (otra vez para invertir, una tercera para deshacer). Arrastra el borde de un encabezado para dar tamaño a una columna, y el espacio entre dos paneles para cambiar su tamaño. La app recuerda dónde dejaste un divisor.

**Details.** Clic derecho en una fila → **Details** para ver lo que hay detrás de sus cifras: los regalos y comentarios de una persona, quién envió un regalo, qué pasó en un momento destacado, cómo fue una batalla.

![Details: los regalos de una persona en un live](images/dark_details.png)

### Pinned accounts

Abre una cuenta y pulsa **Pin**, o haz clic derecho en ella en cualquier sitio → **Pin to the top of every list**. Una cuenta fijada va primero en todas las listas de cuentas de la app, con una pequeña chincheta junto al nombre. Fija todas las que quieras; **Unpin** está en los mismos sitios.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Tu pantalla de inicio. Te saluda y arriba a la derecha tiene **Customise**, **Add account** y **Check all**.

*Cambiado en la 2.3.1 (5 de diciembre de 2026): **Needs attention** indica **All good** cuando nada requiere atención, y un clic en **Live right now**, **Recorded** o **New posts** abre Live, Recordings o Activity. **Check all** ahora es un botón normal.*

**Cuatro contadores** van primero: en directo ahora, grabados en 7 días, publicaciones nuevas en 7 días y cuántas cosas necesitan tu atención. Apunta a **Needs attention** para leer cuáles son.

Debajo, la página es un conjunto de secciones. Una sección solo aparece cuando tiene algo que mostrar.

| Section | What it shows |
|---|---|
| **Live now** | Todos los que están en directo, cada uno con un botón **Watch**. Clic derecho en una fila para el menú de la cuenta. |
| **Recorded and missed** | Las grabaciones más recientes con su duración y tamaño; haz clic en una para reproducirla con su chat. Debajo, cualquier live de los últimos 7 días que no se grabó, con el motivo. |
| **Last live against usual** | Para cada cuenta, los diamantes, el máximo de espectadores y la duración de su último live terminado, marcados como por encima, por debajo o como lo habitual. Haz clic en una fila para abrir ese live. |
| **This week** | Diamantes, y lo que te llevas a casa si lo activaste, de las cuentas que recibieron regalos en los últimos 7 días. |
| **Supporters to thank** | Los que más regalaron en los últimos lives. **Copy thank-you list** copia los nombres como texto sin formato. |
| **Space left** | Espacio libre en el disco que guarda tus datos, con un aviso antes de que la grabación se detenga, y un botón **Manage data**. |
| **Follower trend** | Un gráfico de una cuenta durante 24 horas, 7 días, 30 días o todo el tiempo. |
| **Recent activity** | Los últimos eventos. Clic derecho en uno para repetir el momento o abrir la cuenta; **View all** abre Activity. |

"Lo habitual" es el valor central de los diez lives anteriores de esa cuenta. Un live cuenta como por encima o por debajo a partir de un 40% más o menos que ese valor, y con menos de tres lives anteriores la sección dice que aún no hay suficientes.

**Customise** oculta secciones y cambia su orden: desmarca una para ocultarla, arrastra o usa **Move up** y **Move down**. **Reset** en esa ventana lo devuelve todo. El Home de la app del teléfono muestra las mismas secciones en el mismo orden.

## Live
![Live](images/dark_live.png)

Dos tareas en una página: ver quién está en directo ahora y repetir lives pasados.

### The list on the left
Todas las cuentas que vigilas. **Live now** va primero, con cuánto tiempo llevan en directo, cuántos los ven y una marca REC mientras se graba. **Offline** va después, con cuándo estuvo cada una en directo por última vez y cuántos de sus lives están guardados. Las cuentas fijadas encabezan cada grupo. Búsqueda arriba a la derecha; clic derecho en una cuenta para su menú.

### Watching a live
Elige una cuenta en directo. El vídeo se reproduce a la izquierda y las pestañas están a la derecha. En una ventana estrecha, las pestañas pasan debajo del vídeo. Cuando las pestañas tienen poco espacio, sus nombres se acortan y luego solo se ven sus símbolos; apunta a un símbolo para ver su nombre.

| Tab | What it shows |
|---|---|
| Chat | Comentarios, regalos, follows y entradas según ocurren. Haz clic en un nombre para ver el menú de esa persona. |
| Gifts | Todos los regalos, del más reciente al más antiguo. |
| Top gifters | Todos los que han regalado desde que la app se conectó: diamantes, regalos y proporción. |
| Ranking | La clasificación propia de TikTok para la sala. TikTok envía los primeros puestos actuales; la app conserva a todos los que ha clasificado. |
| People | Todos los vistos en la sala y lo que hizo cada uno. Filtra por rol o busca por nombre. |
| Guests | Quién está en pantalla con el host. Los nombres aparecen cuando TikTok o el chat los revelan. |
| Stats | Viendo ahora, máximo, total de espectadores, tiempo en directo, comentarios, regalos, diamantes, regaladores, follows y likes. |

![Barra de batalla: una batalla por equipos, uno contra uno, cuatro bandos y una batalla terminada](images/battle_bars.png)

Encima del vídeo:

1. **Battle bar.** En una batalla: las dos puntuaciones, el reparto, el tiempo restante y los mejores seguidores de cada bando, y luego el resultado. En una batalla por equipos, cada equipo es un bando, con el nombre de sus hosts y los puntos propios de cada host debajo. Tres o más bandos se muestran como una lista clasificada.
2. **Game board.** En un live con varios invitados: los puntos de todos los que están en pantalla, de mejor a peor, con el host marcado.

Controles en la cabecera del visor: silencio y volumen, **Record**, **Mark** (Ctrl+M) para marcar un momento, el copiloto, abrir en Browse y cerrar.

**Before you go live** en la página Live de una cuenta abre tu lista de comprobación y tu plan semanal. Consulta [Before you go live](#before-you-go-live).

### Past lives
![Lives pasados de una cuenta](images/dark_live_past.png)

Elige cualquier cuenta y selecciona **Past lives** (es la única vista de una cuenta sin conexión). Cada live guardado es una fila con su fecha, duración, máximo de espectadores, diamantes, regaladores, comentarios y si existe una grabación. Haz clic en un encabezado para ordenar y usa el cuadro para encontrar un live. Pulsa la flecha del final de una fila (o doble clic, o Enter) para abrir el live, y los tres puntos para su menú.

![La pestaña Stats de un live pasado](images/dark_pastlive_stats.png)

Un live pasado tiene cuatro pestañas:

1. **Replay.** La grabación con todo lo demás avanzando al compás. Consulta más abajo.
2. **Stats.** Seis cifras clave, un gráfico minuto a minuto, las batallas y los juegos de ese live, y los momentos destacados.
3. **Gifts.** Mejores regaladores, los regalos más grandes y los tipos de regalo de todo el live.
4. **People.** Todos los vistos, los que más chatearon, los invitados y los nuevos seguidores.

Abre un regalo, un invitado, una batalla o un momento destacado en esas pestañas (flecha o doble clic) para llevar Replay a ese momento. **Report** crea una página sobre este live para enviarla al host: consulta [A report of a live to send](#a-report-of-a-live-to-send).

### Replay
![Replay con el chat avanzando al compás](images/dark_replay.png)

Replay tiene la misma disposición que el visor del live, con las mismas siete pestañas en el mismo orden. Cada pestaña muestra el live tal como estaba en el momento que se reproduce, así que Top gifters, Ranking, Guests y Stats cambian mientras se reproduce la grabación, y la barra de batalla y el tablero de juego aparecen encima del vídeo cuando estaban activos.

1. **Timeline.** El morado muestra los tramos grabados. Las marcas amarillas son los regalos más grandes, las azules son invitados que entran, las rojas marcan el inicio o el final de una batalla. Una leyenda bajo la barra nombra cada color con un recuento. Apunta cerca de una marca y un rótulo sobre la barra dice la hora y qué es; haz clic para saltar allí. Un clic en una marca empieza tres segundos antes, para que lo veas ocurrir. Haz clic en cualquier otro punto para saltar a él, o arrastra.
2. **Chat tab.** Filtra por todo, chat, regalos, o follows, invitados y batallas. Busca por palabra o persona. Haz clic en una línea para saltar allí. **Follow the video** mantiene la lista en el momento actual.
3. **Controls.** Reproducir, atrás y adelante 10 segundos, velocidad de 0.5× a 4×, volumen y abrir el archivo.
4. **Varias grabaciones** de un mismo live se unen en una sola línea de tiempo. Donde no hay grabación, el chat y los regalos siguen sin vídeo.
5. **¿Ninguna grabación?** Replay recorre el chat y los regalos con su propio reloj.

![La línea de tiempo de Replay: un rótulo sobre una marca y la leyenda de colores bajo la barra](images/dark_replay_timeline.png)

![Top gifters en el momento que se reproduce](images/dark_replay_gifters.png)

**Whole live.** La última pestaña es la que no se mueve con el vídeo. Cubre el live de principio a fin:

1. Diez cifras: tiempo en directo, máximo y total de espectadores, diamantes y su valor estimado, regalos, regaladores, comentarios, nuevos follows y likes.
2. **What stands out**: quién regaló más y su proporción, cuántas pocas personas dieron la mitad de los diamantes, el regalo más grande, el minuto más activo y cuánto se dio durante las batallas.
3. **Top gifters, whole live**: todos los que regalaron, clasificados, con proporción, regalos, regalo más grande y primer regalo.
4. **How gifting was spread**: la proporción de los 1, 5 y 10 mejores regaladores, los regalos por tamaño y la proporción dada en los primeros y los últimos diez minutos.
5. **Biggest gifts**, **Gift types**, el gráfico minuto a minuto, **Battles**, **Games on screen**, **Most active in chat** y **Highlights**.

Abre una fila para reproducir ese momento. En la pestaña Top gifters, cambia entre **Up to this moment** y **Whole live**.

![El live entero, de principio a fin](images/dark_replay_whole.png)

Replay sigue siendo rápido en lives muy activos: uno con más de 100,000 momentos guardados se abre en menos de un segundo.

### A clip with captions
En un replay, **Clip with captions…** corta un tramo de la grabación, de hasta diez minutos, como vídeo vertical (1080×1920) con el chat de ese tramo grabado en la imagen, y los regalos como líneas resaltadas. Elige la posición (arriba, en medio o abajo, sin tapar los botones de TikTok), el tamaño, un recuadro oscuro tras cada línea y cuántas líneas se ven a la vez.

Lo que no hace: los subtítulos son el chat, no lo que se dijo. La app no convierte el habla en texto. El botón solo aparece cuando el live se grabó, y necesita ffmpeg. La grabación en sí no cambia, y un clip nunca reemplaza a uno anterior. Los clips se guardan en `Clips/<account>` dentro de la carpeta de datos.

![Crear un clip con subtítulos: el tramo, la posición y el tamaño](images/dark_clip_captions.png)

### A report of a live to send

Abre un live pasado y pulsa **Report**; en Analytics es Host → Broadcasts → **Export** → **Report to send to the host…**. Obtienes una página sobre ese live: cuándo fue y cuánto duró, máximo y promedio de espectadores, diamantes y su valor estimado (y lo que te llevas a casa, si está activado), nuevos seguidores y comentarios; a quién agradecer (los que más regalaron, quienes regalaron por primera vez, seguidores que volvieron); los regalos más grandes, los invitados y los resultados de las batallas; qué repetir; y cómo se comparó el live con lo habitual de la cuenta.

**Save HTML** lo guarda como un solo archivo que se abre en cualquier navegador, también en un teléfono. Para hacer un PDF, ábrelo en un navegador e imprímelo. **Copy text** pone el mismo informe en el portapapeles como texto sin formato para una app de chat. **Summary card** crea la imagen resumen. Mientras **Digest after every live** esté activado (Settings → Live helpers, activado por defecto), el informe también se guarda solo en la carpeta Exports después de cada live que la app siguió, y la alerta "After the live" tiene un botón **Report** que lo abre.

El informe nombra a los espectadores y lo que dieron. Envíalo solo a quienes deban verlo. La app no lo envía a nadie: lo envías tú. Se crea con lo que la app vio mientras estaba conectada; donde hay muy poco para comparar, dice "not enough yet".

![Un informe de un live, listo para enviar al host](images/dark_live_report.png)

## Browse
Un navegador completo de TikTok dentro de la app, basado en Chromium. Tus cuentas vigiladas están a la izquierda; haz clic en una para abrir su perfil y luego cambia entre perfil, vídeos y live. Haz clic en un vídeo para reproducirlo en el panel de la derecha, donde también puedes guardarlo. La barra de direcciones acepta cualquier enlace de TikTok.

## Accounts
![Accounts](images/dark_accounts.png)

La lista de la izquierda muestra cada cuenta con su tendencia de seguidores y una etiqueta de Live, Issue, Pending o Disabled. Las cuentas fijadas van primero. Clic derecho en una cuenta para su menú.

**Add account** acepta @usernames y enlaces de perfil de TikTok, uno o varios, y nada más. Mientras pegas, el cuadro dice qué cuentas va a añadir y qué fragmentos no son un nombre de usuario. Solo se pueden vigilar cuentas públicas, y no se usa ningún inicio de sesión.

Para la cuenta seleccionada:

1. **Header:** nombre, @username, bio, seguidores, siguiendo, likes y publicaciones, y **Pin**.
*Cambiado en la 2.3.1 (5 de diciembre de 2026): los botones son **Watch live** (durante un live), **Check now**, **More** y el interruptor **Monitoring**. **More** contiene **Browse their TikTok**, **Overrides…** y **Stop watching and remove…**; la papelera junto al interruptor ya no está.*

2. **Buttons:** **Check now**, **Watch live** (mientras está en directo), **Browse**, **Overrides**, el interruptor **Monitoring** y la papelera.
3. **Overview:** la nota de traspaso, el historial de seguidores y las últimas publicaciones.
4. **Posts & stories:** todo lo guardado. Clic derecho para Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab y Copy link.
5. **Recordings:** los lives grabados de esta cuenta. Abre uno para repetirlo con su chat y sus regalos. Las grabaciones de todas las cuentas juntas están en la página [Recordings](#recordings).
6. **Chat logs:** el chat guardado de cada live conectado. Selecciona y pulsa Delete para quitar; van a la Papelera de reciclaje. El chat de un live cuya grabación está marcada como Keep for ever no se toca, salvo que digas lo contrario.
7. **Followers** y **Following:** las listas guardadas, de 100 en 100, con búsqueda, **Current** y **No longer listed**, **Sync** y **Export CSV**. La lista se ajusta al tamaño de la ventana.

**Overrides** da a una cuenta sus propias horas de comprobación, grabación, descargas y alertas.

**La nota de traspaso** es una nota breve "para quien entre después": qué está previsto y a qué estar atento. Todos los emparejados con la app del teléfono pueden leerla. Consulta [Working with a team](#working-with-a-team).

*Cambiado en la 2.3.1 (5 de diciembre de 2026): quita una cuenta con **More** → **Stop watching and remove…**; el resto es como se indica abajo.*

**Quitar una cuenta** (la papelera) pregunta antes. El cuadro se abre al instante y cuenta los archivos de la cuenta en segundo plano; luego ofrece **Also remove its library** con el número de archivos y su tamaño. Márcalo y sus publicaciones, historias, grabaciones, registros de chat, clips y exportaciones van a la Papelera de reciclaje. Una carpeta que contiene grabaciones marcadas como Keep for ever se queda donde está, y también las carpetas que comparte otra cuenta.

## Recordings

![Recordings: todas las grabaciones de todas las cuentas en una lista](images/dark_recordings.png)

Todas las grabaciones de todas las cuentas en una lista, las más recientes primero. Busca por nombre de cuenta o fecha (un día de la semana también sirve), o elige una cuenta arriba. Las columnas son cuenta, fecha, duración, tamaño, estado y archivo.

| Do this | How |
|---|---|
| Reproducir con su chat y regalos | **Play**, la flecha, doble clic o Enter |
| Abrir en tu propio reproductor de vídeo | Los tres puntos → **Open in your video player** |
| Encontrar el archivo | **Show in folder** |
| Protegerla de toda limpieza | **Keep for ever** |
| Reproducirla o guardarla en un teléfono | Los tres puntos → **Send to phone…** |
| Borrarla | **Delete**, o la tecla Del. Va a la Papelera de reciclaje tras una pregunta |

**Keep for ever.** Ninguna limpieza, manual o automática, quita una grabación conservada, el chat y los regalos de su live, ni una imagen hecha a partir de ella. "Recordings to keep per account" tampoco la toca. Borrar a mano una grabación conservada pregunta antes por ella con su nombre.

**Send to phone…** muestra un código. Escanéalo con un teléfono emparejado con la app del teléfono y en la misma Wi-Fi: la grabación se reproduce allí, y el navegador del teléfono puede guardarla. El código no contiene ninguna clave, así que a un teléfono sin emparejar se le pide emparejarse primero. Necesita la app del teléfono activada (Settings → Phone app).

### Status and missed lives

La segunda pestaña de la página, y la franja junto a las pestañas, responden a "¿funciona la grabación?".

**Recording status** dice **Recording**, **Armed** (los lives se grabarán solos) o **Not armed**, en una frase, con el espacio libre de la unidad de las grabaciones. **Accounts** lista cada cuenta como grabada sola o no, con el motivo. Un problema, como la falta de ffmpeg o un disco lleno, se muestra con un botón que lo arregla.

**Missed lives** lista tres tipos:

| Kind | Meaning | Alert? |
|---|---|---|
| **Not recorded** | Hubo un live y no se hizo ninguna grabación, por ejemplo porque el disco estaba lleno, no se encontró ffmpeg o la app no pudo entrar | Yes |
| **Recorded in part** | La grabación empezó tarde, se cortó o llegó a su duración máxima. La entrada dice cuánto falta | Yes |
| **May have been missed** | La app no pudo comprobar durante veinte minutos o más: estaba cerrada, el PC estaba en reposo, las comprobaciones estaban en pausa, o no se pudo llegar a TikTok o limitaba las comprobaciones | No, solo listado |

Lo que no puede hacer: la app no puede saber si alguien salió en directo mientras no estaba en marcha. "May have been missed" te dice cuándo no estaba mirando, no que hubiera un live. Una cuenta con la grabación desactivada aparece como "Recording was off for this account", sin alerta.

![Estado de la grabación y lista de lives perdidos](images/dark_recordings_status.png)

## Activity
La línea de tiempo de todo lo que la app detectó. Filtra por tipo (Live, Posts, Profile, Guests & audience, System), por cuenta, por periodo o por texto. Abre una entrada con su flecha o con doble clic. Los tres puntos, o un clic derecho, dan **Replay this moment of the live**, los regalos y las personas del live, la publicación o el archivo, y submenús para la persona y la cuenta implicadas.

## Analytics

Para hosts y editores. Todo lo de aquí se calcula a partir de lives a los que la app estuvo conectada, así que vigila tu propia cuenta para obtener tus propias cifras. Elige la cuenta arriba a la derecha.

La página tiene una barra a la que obedecen todas las vistas: el **period**, si **comparar con el periodo anterior**, **cuánto vale un diamante** y la **Goal** mensual de la cuenta. Debajo hay seis lentes.

| Lens | Views |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (informe de una página, PDF, resumen del año), Hosts side by side, Rival, Income by month |
| **Explore** | Divide los lives guardados como quieras (consulta [Explore](#explore-slice-and-dice)) |

Cada vista responde una pregunta y tiene la misma forma: la respuesta en una o dos frases, las cifras principales, un gráfico y luego las tablas. Las tablas se ordenan, se exportan y abren Details como cualquier otra.

![Resumen de Analytics](images/dark_analytics_overview.png)

**Summary.** Cada lente se abre en su **Summary**, la primera pestaña de su fila: las dos o tres respuestas principales de esa lente con su cifra principal, un gráfico y una lista de todas las vistas de la lente con lo que dice cada una. **See more** bajo una respuesta, o **Open** junto a una vista, muestra esa vista completa. El resumen se calcula en segundo plano, así que la página se abre al instante y lo indica mientras trabaja.

![El resumen de una lente: las respuestas principales, un gráfico y todas las vistas de la lente](images/dark_analytics_summary.png)

**En una ventana estrecha** la barra y las pestañas se mantienen en una sola línea cada una. Un control que no cabe pasa a **More** al final de la barra; las pestañas que no caben esperan bajo **More views**, y las lentes bajo **More lenses**. No se quita nada.

**El periodo** puede ser todo el tiempo, los últimos 7, 30 o 90 días, este mes, el mes pasado, este año, o **Custom dates…** para dos fechas cualesquiera.

**Host → Broadcasts** es la lista de lives: una fila por cada live guardado con su fecha, duración, máximo de espectadores, diamantes, regaladores, comentarios y si hay una grabación. Haz clic en una fila para ver su informe debajo; pulsa la flecha del final de la fila (o doble clic, o Enter) para abrir el live con su replay, y los tres puntos para su menú. La misma lista se usa dondequiera que la app muestra lives pasados.

**Gifters → Over time** es el reparto de regalos a lo largo del periodo, dividido en días, semanas o meses (elegido por ti, o elige con **Steps**): diamantes, valor, regalos, regaladores y el mejor regalador de cada paso, y luego quién regaló a lo largo del periodo. Cambia **This account** a **All accounts together** para sumar todas las cuentas. Debajo se muestran lado a lado todas las cuentas que has añadido, paso a paso y en total, cada una con su propio valor del diamante.

![Regalos a lo largo del tiempo](images/dark_analytics_giving.png)

<table>
<tr>
<td><img src="images/dark_analytics_winback.png" alt="Win-back list"></td>
<td><img src="images/dark_analytics_cohorts.png" alt="Loyalty by week"></td>
</tr>
<tr>
<td><img src="images/dark_analytics_repeat.png" alt="What to repeat"></td>
<td><img src="images/dark_analytics_timing.png" alt="Gift timing"></td>
</tr>
</table>

Algunas de las vistas y la pregunta que responde cada una:

| View | What it answers |
|---|---|
| Host → Broadcasts | ¿Cómo fue un live? Informe, momentos destacados, clips, Replay, vídeo de momentos destacados y exportaciones. |
| Host → Scorecard | ¿Cómo van mis lives en general? Conclusiones, ocho cifras clave con su cambio, un gráfico live a live, todos los lives en una tabla, la fidelidad de la audiencia y el historial de batallas. |
| Host → Best times | ¿Cuándo van mejor mis lives? Un mapa de calor de semana por hora. |
| Gifters → Gifters | ¿Quién regala y cómo está cambiando? Todos los regaladores con segmento y tendencia, en ascenso, alejándose, nuevos regaladores y quién vuelve. |
| Gifters → Gifts | ¿Qué recibo? Totales y valor, tipos de regalo, tamaños, momentos, rachas y segmentos. |
| Gifters → Supporters | ¿Quién se presenta? Todos los que regalaron o chatearon, con notas y **Gone quiet**. |
| Audience → Followers | ¿Qué live o publicación atrajo seguidores, y a cuál siguieron pérdidas? |
| Audience → Guests | ¿Qué pasó mientras cada invitado estaba en pantalla? ¿Qué hosts comparten audiencia? |
| Reports → Rival | ¿Cómo me comparo con otro host que vigilo? |

![Scorecard](images/dark_scorecard.png)

![Tablero de regaladores](images/dark_gifters.png)

### Posts: scoreboard, growth and best time

El lente **Posts** se hace con lo que la comprobación de publicaciones ya guarda: las vistas y los likes públicos de cada publicación reciente, anotados cada hora más o menos durante sus primeros 14 días (Settings → Posts → Performance). No se descarga nada extra, y las historias no se cuentan.

| View | What it shows |
|---|---|
| **Scoreboard** | Cada publicación con sus vistas, likes y tasa de likes, y sus vistas tras 1 hora, 24 horas y 7 días. Cada una de las tres se marca **above**, **below** o **usual**. |
| **Growth** | Si cada publicación **still growing** o **finished**, cuándo se estancó una publicación terminada, cómo va ahora una publicación reciente frente a lo habitual, y una curva de vistas desde que se publicó para las publicaciones más nuevas. |
| **Best time to post** | Día de la semana y hora de publicación frente a las vistas a las 24 horas. |

**Comentarios, compartidos y participación.** Las mismas lecturas ahora también anotan los comentarios y los compartidos de cada publicación, a partir del listado que la comprobación de publicaciones ya obtiene. El Scoreboard los muestra en tres columnas al final de la tabla, **Comments**, **Shares** y **Engagement** (likes, comentarios y compartidos sumados, divididos entre las vistas, a partir de 100 vistas), con una tarjeta para cada una encima. Una publicación leída solo antes de esta versión muestra –, nunca 0.

![Scoreboard de publicaciones: cada publicación frente a lo habitual de la cuenta](images/dark_analytics_scoreboard.png)

Cómo leerlas:

1. **Lo habitual** es el valor central, a la misma edad, de las 20 otras publicaciones más recientes de la cuenta. Una publicación solo se llama above o below cuando al menos 5 otras publicaciones tienen una lectura a esa edad; hasta entonces muestra solo la cifra. Above es al menos 1.25 veces lo habitual, below como mucho 0.8 veces.
2. **Un guion (–) significa desconocido.** Las lecturas se hacen con una hora de diferencia más o menos, así que las "vistas tras 24 horas" se calculan entre las lecturas de uno y otro lado. Cuando ninguna lectura está lo bastante cerca, como en una publicación que ya era antigua cuando añadiste la cuenta o una publicada con la app cerrada, la app muestra – y no adivina.
3. **Finished** significa que las lecturas de las últimas 24 horas añadieron menos de un 2% a las vistas de la publicación. Con menos de 24 horas de lecturas, una publicación es **too new to say**.
4. **El mejor día y la mejor hora** se nombran solo cuando al menos dos días (u horas) tienen 3 publicaciones cada uno; si no, la vista dice "not enough posts yet". El día y la hora son los de tu ordenador. Muestra cuándo han ido bien tus publicaciones, no por qué.
5. **La tasa de likes** es los likes divididos entre las vistas, mostrada a partir de 100 vistas.

Las tres cifras (5 publicaciones para lo habitual, 3 publicaciones para un día o una hora, y el múltiplo de abajo) están en Settings → Goals & reports → Analytics.

**Una publicación despega.** Cuando una publicación de entre 1 hora y 3 días tiene al menos 100 vistas y al menos 3 veces las vistas que suelen tener tus publicaciones a la misma edad, la app te avisa una vez por esa publicación, en el PC y en tu teléfono, y la añade a Activity. Los interruptores de la ventana emergente y del teléfono están en Settings → Notifications → **A post is taking off**. El múltiplo se puede fijar por cuenta. La alerta necesita una lectura reciente, así que llega solo mientras la app está en marcha.

Las mismas tres vistas están en la app del teléfono bajo **Insights**: Posts, Post growth y Best time to post.

### Explore: slice and dice

![Explore: diamantes por día de la semana y hora del día, como mapa de calor](images/dark_insights_explore.png)

**Explore** responde preguntas que ninguna vista fija plantea. Elige qué contar (regalos, comentarios, follows, compartidos o lives), cómo sumarlo (recuento, diamantes, valor, personas distintas, por live o proporción del total), qué es cada fila y, si quieres, qué es cada columna. La cuenta y el periodo son los de la barra, como en cualquier otra vista.

| Rows and columns can be | |
|---|---|
| Time | Día de la semana, hora del día (franjas de cuatro horas), hora, día, semana, mes, el live, minutos desde el inicio del live (pasos de diez) |
| People and gifts | Persona, segmento de regalador (whale, regular, new…), regalo, tamaño del regalo |
| What was going on | Durante una batalla (sí o no), invitado en pantalla (sí o no) |

1. **Dos dimensiones se muestran como mapa de calor**: cuanto más oscura la celda, mayor la cifra, con totales al final de cada fila y columna. Una dimensión se muestra como barras. **Show as** cambia a la tabla simple en cualquier momento.
2. **Haz clic en una celda, una barra, una fila o una columna** y **Behind the numbers** lista los regalos, comentarios o follows que la forman. Haz doble clic en uno para reproducir ese momento en Replay; clic derecho en una persona para su menú.
3. **Filters**: durante las batallas o fuera de ellas, con invitado o sin él, regalos de al menos tantos diamantes, una persona, un regalo. **Clear filters** vuelve a mostrar todo.
4. **Compared with the period before**: cuando la barra compara, el resumen dice cómo cambió el total, y un corte por una dimensión que no sea una fecha recibe las columnas **Period before** y **Change**.
5. **Views**: seis iniciales (cuándo entran los diamantes, regalos a lo largo de un live, quién regala en las batallas, tipos de regalo por mes, chat por hora del día, segmentos e invitados) y las vistas que guardas con **Save view**. Clic derecho en una tuya para renombrarla, reemplazarla o borrarla. El corte que se muestra se recuerda al cerrar la app.
6. **Export** guarda la tabla del corte como archivo CSV.

"Stands out" nombra la celda más grande cuando es al menos una vez y media la celda central; dice dónde mirar, no por qué. Un dato sin valor para una dimensión (un comentario no tiene regalo) se lista bajo –. Solo se cuentan los lives guardados.

### Thank-you list

**Gifters → Thank-you list** se crea después de cada live, para el live más reciente del periodo de la barra. Lista a los que más regalaron y lo que enviaron, las personas que regalaron por primera vez, los seguidores que volvieron tras faltar a tres lives o más, las personas que regalaron en tres o más lives seguidos, los nuevos seguidores y los invitados. Tres botones **Copy** ponen texto ya preparado en el portapapeles: uno corto para un pie de foto, uno más largo para un comentario fijado y los @handles solos.

Los nombres son como los escribió cada espectador. "First time" y "back" se juzgan respecto a los lives que la app ha guardado, no respecto a lives que no grabó. La app no publica nada: tú pegas el texto donde quieras.

### Income by month

**Reports → Income by month** suma cada mes de un año: lives, horas en directo, diamantes, su valor estimado según tu valor del diamante y, cuando **Show take-home money** está activado (Settings → Goals & reports → Take-home), la parte de la plataforma, la comisión de la agencia y lo que queda. Muestra el año en el que termina el periodo de la barra. **Save as a spreadsheet (CSV)** y **Save a page to print** escriben la tabla en la carpeta Exports con el valor del diamante, los porcentajes, la moneda, la fecha y las cuentas indicados arriba.

Son estimaciones a partir de los regalos que la app vio en lives guardados. No son las cifras de pago de TikTok. Falta un live que la app no grabó, y un live que solo vio en parte es parcial: la última columna cuenta los lives de un mes en los que la app perdió la conexión, no oyó nada durante cinco minutos o más, o se detuvo antes del final. La app no puede saber cuándo entró en un live que ya había empezado.

![Income by month: una estimación a partir de los regalos que la app vio](images/dark_analytics_income.png)

### Numbers from TikTok Studio

**Audience → From TikTok Studio** muestra cifras que el dueño de la cuenta descargó de TikTok, junto a lo que la app midió por sí misma. La app no inicia sesión en TikTok para esto; tú eliges el archivo descargado.

1. En TikTok Studio (en la web, con la sesión iniciada como dueño de la cuenta), abre las páginas de analíticas. Cada una tiene una forma de descargar sus datos para un rango de fechas, como archivo CSV o XLSX. TikTok cambia estos botones de vez en cuando, así que busca **Download data** o **Export** cerca del rango de fechas.
2. En TT HostKit, abre Analytics → Audience → From TikTok Studio y pulsa **Import from TikTok Studio…**, y luego elige el archivo.
3. Revisa la vista previa. Lista todas las columnas del archivo, con ejemplos, y dice cuáles conocía la app por su nombre. Define qué es una columna desconocida, consérvala con su propio nombre o déjala fuera. Si las fechas se pueden leer de dos formas (03/04 como 3 de abril o 4 de marzo), elige cuál.
4. Pulsa **Import**. No se guarda nada antes de esto. Importar el mismo archivo otra vez no cambia nada; un archivo más reciente reemplaza las cifras de los días que cubre.

Lee la vista previa con cuidado. La app se escribió sin una muestra de archivos propios de TikTok, así que los nombres de columna que conoce son las mejores conjeturas, y TikTok puede nombrarlas de otra forma en tu idioma o cambiarlas. Por eso no se guarda nada hasta que hayas visto todas las columnas.

Los archivos con una fila por día funcionan mejor. La app lee el archivo en tu ordenador y no lo envía a ninguna parte, nunca calcula fórmulas que contenga y rechaza archivos demasiado grandes o que no sean una hoja de cálculo simple. Las cifras importadas siempre se marcan como cifras que importaste de TikTok: la app no las midió y no puede comprobarlas. **Remove imported numbers…** las quita de nuevo para esa cuenta y no toca nada más.

La Thank-you list, Income by month y las cifras de Studio también están en la app del teléfono bajo **Insights** (la importación de un archivo se hace en el PC).

### Gifter profile
![Gifter profile](images/dark_gifter_profile.png)

Haz clic derecho en cualquier regalador y elige **Gifter profile**. Una ventana muestra lo que un espectador da a un host: segmento, tendencia, diamantes, valor, puesto y proporción, lives en los que regaló, regalo más grande, en qué momento de un live suele regalar, regalos durante batallas o con un invitado en pantalla, regalos favoritos y una tabla live a live. Cambia entre **All time**, 90, 30 o 7 días y **One live**; dentro de un live ves cada regalo con un salto a ese momento.

### On a broadcast
Elige un live en Host → Broadcasts:

1. **Replay** reproduce la grabación con el chat y los regalos.
2. **Highlight reel** corta los mejores momentos en un solo vídeo vertical. El live debe haberse grabado.
3. **Clip**, junto a cada momento destacado, corta ese momento con ffmpeg.
4. **Export** da el informe para enviar al host, el informe del broadcast (HTML), la lista de capítulos, el CSV de marcadores, el EDL de DaVinci Resolve, los subtítulos del chat (SRT) y el CSV del chat, y las tarjetas para compartir.

### Buttons at the top of Analytics
1. **Weekly digest** crea ahora el resumen de una página de esta semana. También se crea el día y a la hora indicados en Settings → Weekly digest.
2. **Co-pilot** abre el copiloto, descrito a continuación.

## The live co-pilot and tools for a live

El copiloto es una pequeña ventana siempre visible para tu propio live: preguntas sin responder, seguidores que han vuelto, gente nueva en el chat, alertas y tu meta. Ábrelo con **Co-pilot** en Analytics o con el botón del ojo en el visor del live. Puede abrirse solo cuando tu propia cuenta sale en directo (Settings → Live co-pilot).

Una cosa vale para todo lo de aquí: **la app solo lee un live. No puede escribir en el chat.** Las reglas y los resultados los dices tú en voz alta.

El botón de menú de la parte superior elige qué paneles se muestran; un panel vacío dice qué aparecerá en él. La ventana tiene tres pestañas: **Chat**, **Giveaway** y **Poll**.

![El copiloto con sus pestañas Giveaway y Poll y el botón del altavoz](images/copilot_tools.png)

### Before you go live

Ábrelo desde **Before you go live** en la página Live de una cuenta, o desde el menú del copiloto.

1. **Checklist.** Tu propia lista para marcar antes de empezar. Las marcas se borran cuando termina el live.
2. **Weekly plan.** Tus franjas de live de la semana. Recibes una alerta antes de cada franja, 15 minutos antes salvo que cambies **Remind me**, como ventana emergente en el PC y, si las alertas del teléfono están activadas, en tu teléfono. El plan dice si la última franja se cumplió.
3. **Suggested time.** Cuando hay tres lives guardados, se sugiere una hora a partir de tus Best times.

Lo que no hace: no inicia un live ni publica nada, y un recordatorio llega solo mientras la app está en marcha. "No live was seen" significa que la app no detectó ninguno; un live que no vio no se cuenta.

### Voice and sound alerts

Haz clic en el botón del **altavoz** del copiloto. Mientras el copiloto está abierto para un live, el PC puede decir un regalo igual o superior a un tamaño que elijas ("Maya sent a Lion"), la llegada de un gran seguidor y, si los activas, nuevos seguidores y preguntas. Cada evento puede ser un sonido corto en su lugar. Los ajustes también están en Settings → Live helpers → Voice alerts.

1. Las líneas nunca se solapan. En una tormenta de regalos se descartan las líneas más antiguas en espera, y una línea que ha esperado demasiado se omite.
2. El botón del altavoz silencia al instante.
3. Los nombres se leen como los escribió el espectador, sin emoji. Las personas que has borrado nunca se nombran.

Lo que no hace: funciona solo mientras el copiloto está abierto para ese live, y se oye solo en tu PC; no se envía nada al live. Si tu stream captura el sonido del PC, tus espectadores también lo oyen. Un PC sin voz instalada reproduce los sonidos cortos en su lugar.

### Giveaway

En la pestaña **Giveaway**, define quién participa: personas que escribieron una palabra clave, enviaron un regalo (de cualquier tamaño, o desde un número de diamantes) o siguieron durante el live. Elige una participación por persona o una por acción, cuántos ganadores, y si se excluye a los ganadores anteriores. La pestaña muestra cuántas personas participan. **Draw** elige con la fuente aleatoria segura del ordenador.

Cada sorteo, y cada nuevo sorteo, se guarda en el **draw log** de este PC con su regla y el número de participantes; un nuevo sorteo se marca como tal. **Copy proof** da la hora, la regla, cuántos participaron y el ganador, para pegarlo donde tus espectadores puedan verlo.

Lo que no hace: no anuncia al ganador ni lo contacta, y cuenta solo lo que la app vio en el chat mientras estaba conectada.

### Poll

En la pestaña **Poll**, escribe de dos a ocho opciones, fija cuánto dura, pulsa **Start poll** y lee en voz alta la línea que se muestra. Los espectadores votan escribiendo el número o la palabra de una opción. Se cuenta un voto por persona, el primero o el último según elijas. Una línea que nombra dos opciones se ignora.

Lo que no hace: la app no puede publicar la encuesta en el chat, y cuenta solo los comentarios que llegan mientras el copiloto está abierto con la encuesta en marcha.

### Poll and winner on your stream

Con los overlays activados (Settings → Live helpers → **Overlays for OBS**), `/poll` y `/winner` son páginas de fuente de navegador para la encuesta en marcha y el nombre del ganador, junto a la barra de meta, la clasificación y los regalos recientes. Solo se muestran después de pulsar **Show on overlay**. Los overlays se sirven solo en este PC.

## Search
![Search](images/dark_search.png)

Encuentra cualquier comentario, regalo, follow, invitado o batalla en cualquier live guardado.

1. Escribe palabras: cada palabra debe aparecer en el mensaje, el nombre del regalo o el nombre de la persona.
2. Acota por tipo, cuenta, periodo, persona (**From**) y tamaño del regalo.
3. La línea de resumen cuenta resultados, personas, lives y diamantes.
4. Abre un resultado (la flecha, o doble clic) para repetir ese momento exacto. Los tres puntos dan el menú de la persona o **Only this person**.
5. **Export CSV** guarda los resultados.

## Capture and share

**Capture** en la parte inferior de la barra lateral abre el menú Capture. Sus atajos funcionan en todas las ventanas de la app.

| Do this | How | Result |
|---|---|---|
| Captura de pantalla | **Ctrl+Shift+S** | PNG de la ventana en primer plano, copiado al portapapeles |
| Grabar | **Ctrl+Shift+R** para empezar y detener | MP4 con el sonido del PC |
| Guardar los últimos 30 segundos | **Ctrl+Shift+L** | Un clip cortado de la grabación del live en curso |
| Modo presentación | **Ctrl+Shift+P**, **Esc** para salir | Sin barra lateral, texto más grande, una ventana 9:16 |
| Un panel | Clic derecho en un tablero → **Save as image** o **Record this** | Solo ese tablero |

Las capturas se guardan en `Screenshots/<account>` dentro de la carpeta de datos; los clips en `Clips/<account>`.

![Modo presentación](images/dark_presentation.png)

**Share cards.** Analytics → Host → Broadcasts → **Export** → **Share card** crea una imagen con las cifras del live: los mejores regaladores con sus fotos de perfil, un resultado de batalla, un hito o el resumen del live. **Animated card** crea un vídeo corto de la carrera de la clasificación, la cuenta de diamantes o la puntuación de la batalla. **End-of-live pack** reúne en una carpeta la tarjeta resumen, la tarjeta de mejores regaladores, los subtítulos y el vídeo de momentos destacados. Cada tarjeta se abre en una vista previa y se copia al portapapeles con un pie de foto redactado.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: dos colores de marca, tu crédito y tus hashtags, para toda la app o por cuenta. Los tamaños son 9:16, 1:1 y 16:9.

**Safe-zone guide.** Muestra dónde están los botones y el pie de foto de TikTok. Solo se dibuja en las vistas previas y en el modo presentación, nunca en un archivo guardado.

## Settings
![Settings](images/dark_settings_notifications.png)

Cada temporizador e interruptor se guarda al cambiarlo. Cada uno tiene una explicación de una línea, y el cuadro de búsqueda de la parte superior encuentra un ajuste por su nombre. Las secciones son Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage y Updates. Consulta la [referencia de ajustes](settings.md).

### Essentials and Advanced

La primera entrada, **Essentials**, muestra en una sola página las dos docenas de ajustes que la mayoría necesita. En todas las demás secciones esos van primero y el resto está bajo **Advanced: N more settings**, que se abre con un clic y se queda como lo dejaste. **Show all advanced**, junto al cuadro de búsqueda, los abre en todas partes. La búsqueda siempre mira todos los ajustes, dice cuántos encontró y abre lo que coincide.

![Settings: la página Essentials](images/dark_settings_essentials.png)

### Show these areas

En Essentials y en General. Oculta las partes de la app que no usas: Browse, Analytics, Search, Activity, Recordings y el copiloto del live. Una página oculta sale del menú, y su Ctrl+número no hace nada. No se borra nada; vuelve a activarla cuando quieras. Settings y About siempre se muestran.

### First-run setup

La primera vez que la app arranca sin cuentas, cuatro pasos breves ofrecen añadir una cuenta, elegir qué se graba, configurar alertas y horas de silencio, y activar la app del teléfono. El primer paso tiene la lista Language en la parte superior. Cada paso se puede omitir, y cada elección es un ajuste normal. **Run setup again**, al final de Essentials, lo abre en cualquier momento.

### Language

La app está en 26 idiomas: English, Gujarati y Nepali, luego Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu y Vietnamese. Hasta que elijas, usa el idioma de tu PC si lo tiene, y English en caso contrario.

![Settings, General: la lista Language con el botón English al lado](images/dark_settings_language.png)

![El dashboard en guyaratí](images/dark_dashboard_gujarati.png)

![El dashboard en árabe, dispuesto de derecha a izquierda](images/dark_dashboard_arabic.png)

En estas dos imágenes las líneas de actividad siguen en inglés: se guardaron antes de cambiar el idioma, y las líneas guardadas conservan el idioma en que se escribieron.

Hay tres sitios para elegir:

1. **Settings → General → Language**, el primer ajuste de esa página. También está en Essentials.
2. La primera pantalla de la configuración inicial.
3. El menú del icono de la bandeja → **Language**. En otro idioma la entrada muestra juntas su propia palabra y "Language", y English va primero en la lista con un globo.

Cada idioma aparece en su propia escritura con su nombre en inglés. La app cambia al instante, sin reiniciar: el menú, todas las páginas, la bandeja y las alertas. Una ventana que ya está abierta por su cuenta (un replay, el copiloto, el visor del live) conserva su texto hasta que la abras de nuevo.

**El botón English.** Junto a la lista hay un botón marcado **English**. Está escrito en inglés sea cual sea el idioma de la app, para que una persona que no puede leer la pantalla pueda encontrarlo. Un clic devuelve la app al inglés.

Lo que sigue al idioma:

- **De derecha a izquierda.** En árabe y urdu toda la ventana se dispone de derecha a izquierda. Los gráficos, la línea de tiempo de Replay y el vídeo mantienen su dirección, porque el tiempo corre igual en ambas.
- **Fechas, números y plurales.** Nombres de meses y días, el orden de una fecha, cómo se agrupan los dígitos y formas como "1 gift" y "5 gifts". Los dígitos son siempre del 0 al 9.
- **La app del teléfono.** Sigue al PC. En un teléfono, **More → Language** elige otro solo para ese teléfono.
- **Lo que envías.** Un informe, una tarjeta para compartir, una lista exportada y una alerta a Discord o Telegram se escriben en el idioma en que está la app en ese momento. Los nombres de archivo y las fechas dentro de un archivo CSV conservan una sola forma en todos los idiomas, para que se ordenen y se abran en cualquier parte.
- **Listas que escribes.** En Add accounts, en las palabras clave del chat y en los ajustes de lista del copiloto y de Analytics, la coma de un teclado japonés, chino, árabe o urdu separa elementos igual que la coma normal.

Lo que no hace:

- **Las traducciones se hicieron con máquina.** Ningún hablante nativo las ha leído todavía, así que alguna redacción será rígida o incorrecta. Para corregir una, consulta [The app in other languages](translating.md#8-translating-a-language) o [abre una incidencia](https://github.com/tthostkit/tthostkit/issues).
- **El sitio web y esta ayuda solo están en inglés**, y también el instalador y las líneas de instalación.
- **El chat, los nombres, los nombres de regalos y los títulos de los lives se muestran tal como los envía TikTok.** La app no traduce lo que escribió la gente, y tus propias notas quedan como las escribiste.
- **Algunos botones del propio sistema** (Yes, No, Cancel) siguen en inglés.
- **Las palabras clave escritas siguen en inglés.** Donde un ajuste te pide escribir una palabra clave de una lista que muestra, escribe la palabra en inglés que se muestra.
- **Las entradas antiguas conservan su idioma.** Una alerta en Activity, el registro de sorteos de un giveaway y la lista de comprobación de un plan quedan en el idioma en que se crearon.

### Moving to another PC

**Settings → Storage → Move to another PC.** Copia tus datos una vez; no mantiene sincronizados dos PC después.

1. En el PC antiguo pulsa **Make a file to take to another PC**. La base de datos, tus ajustes y las fotos de las cuentas vigiladas siempre entran. Marca lo que quieras añadir: chat y regalos de los lives (necesarios para Replay, Search y Analytics de lives pasados), publicaciones guardadas, grabaciones. Cada uno muestra su tamaño antes de empezar, y se comprueba el espacio libre de la unidad que elijas.
2. Copia el archivo al PC nuevo y pulsa allí **Import a file from another PC**. Ves lo que hay en el archivo junto a lo que hay en ese PC antes de que cambie nada.
3. Reinicia TT HostKit cuando lo pida. Las listas importadas ocupan su lugar en ese reinicio.

Importar **reemplaza** las cuentas, lives, publicaciones, actividad y personas de ese PC por las del archivo. No se pueden fusionar dos conjuntos. Se conserva una copia de la base de datos anterior en la carpeta Backups de la carpeta de datos. Las grabaciones, los archivos de chat y las publicaciones que ya están en ese PC nunca se borran ni se sobrescriben.

Lo que no está en el archivo: los ajustes de la app del teléfono, tu clave de emparejamiento y la lista de personas que pueden conectarse (activa la app del teléfono y empareja de nuevo; una importación conserva los emparejamientos y la lista del PC en el que se ejecuta), las carpetas, el proxy y la ruta de ffmpeg del PC antiguo y, salvo que marques **Include my alert keys**, tu tema y token de ntfy, el enlace del webhook de Discord y el token del bot y el ID del chat de Telegram.

Mantén el archivo en privado. Es un archivo zip normal sin contraseña. Contiene el chat, los nombres y los regalos de otras personas de tus lives, y tus notas sobre espectadores. Bórralo cuando termine la mudanza.

## The phone app

**Settings → Phone app** activa una versión de TT HostKit del tamaño de un teléfono que tu propio PC sirve a teléfonos de tu red doméstica. Escanea el código de esa página con la cámara de un teléfono para emparejarlo. El teléfono muestra las mismas secciones de inicio que el Dashboard, quién está en directo, todos los lives guardados con su grabación y su chat, regaladores y analíticas y, si **Let the phone make changes** está activado, puede pausar, comprobar ahora, grabar, marcar un momento y añadir una cuenta. Nunca puede borrar nada. La app del teléfono está en el idioma del PC; **More → Language** en un teléfono elige otro solo para ese teléfono. **New key** cambia solo tu propio código: los teléfonos emparejados con él escanean el nuevo, y las personas que añadiste conservan sus propios enlaces.

Si otras personas te ayudan con tus lives, da a cada una un enlace propio en **People who can connect**, con acceso total o solo para ver. El emparejamiento, el acceso, las notas, la seguridad y las soluciones están en [TT HostKit en tu teléfono](phone.md).

## Working with a team

Cuatro cosas permiten que otras personas sigan tus lives sin sentarse a tu PC. Cada una está desactivada hasta que la actives.

| What | Where | Who sees what |
|---|---|---|
| Un enlace de la app del teléfono para cada ayudante | Settings → Phone app → **People who can connect** | Todos los emparejados ven lo que la app ha guardado: lives, chat, regalos, seguidores, grabaciones, analíticas. **View only** limita lo que una persona puede cambiar, no lo que puede ver. Solo red doméstica. |
| Notas compartidas | El Overview de una cuenta (nota de traspaso); la página de un seguidor (nota sobre un espectador) | Notas de traspaso: todos los emparejados. Notas sobre espectadores: nadie en un teléfono hasta que actives **Show notes about viewers in the phone app**. |
| Alertas a Discord o Telegram | Settings → Notifications → **Alerts for a team** | Todos los de ese canal o chat leen el texto de las alertas que elegiste. |
| Un informe de un live | **Report** en un live pasado | Quien reciba el archivo o el texto que envíes. |

La explicación completa de quién puede ver qué, y las buenas prácticas para un equipo, están en [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).

### Alerts to a team's Discord or Telegram

**Settings → Notifications → Alerts for a team** envía las alertas que elijas a un canal de Discord o a un chat de Telegram, para que un equipo de apoyo las vea sin sentarse a este PC. Necesitas tu propio webhook de Discord o tu propio bot de Telegram; la app no trae ninguno.

- **Discord:** en los ajustes del canal abre Integrations → Webhooks → New Webhook → Copy Webhook URL, y pega el enlace.
- **Telegram:** crea un bot con @BotFather, añade el bot a tu grupo y pega el token del bot y el ID del chat del grupo.

Activa el canal y pulsa **Send a test message**. Qué alertas van allí se elige por alerta en la tabla **Events** (bajo Advanced en la misma página), en las columnas de Discord y Telegram. Al principio están marcadas estas: entró en directo, el live terminó, una publicación despega, la grabación terminó, errores repetidos y el resumen después de un live. No molestar, las horas de silencio y el interruptor "Alerts on" de una cuenta también se aplican a estas.

Qué se envía, y a quién: el texto de cada alerta que marcaste (la cuenta, qué pasó y, en algunas alertas, el nombre de un espectador o palabras del chat) y un enlace si la alerta lo tiene. Ni imágenes ni archivos. Va a Discord o Telegram, y todos los de ese canal o chat pueden leerlo. No se envía nada hasta que actives un canal.

El enlace del webhook y el token del bot funcionan como contraseñas. Se guardan en el archivo de ajustes de este PC, se escriben ocultos y nunca se escriben en el registro. Si uno se filtra, borra el webhook en Discord o revoca el token con @BotFather y pega uno nuevo.

## About and Logs
**About** tiene la versión, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, las versiones de las herramientas y la ubicación de todos los archivos.

**Logs** se abre desde About: **Open logs** muestra lo que está haciendo la app, con un filtro de nivel, y **Open log folder** abre los archivos. **Ctrl+Shift+G** abre Logs desde cualquier sitio.

Las actualizaciones se comprueban antes de instalarse: la lista de sumas de verificación de la versión debe estar firmada con la clave del proyecto, y la descarga debe coincidir con la lista. Consulta [Updating](updating.md).

En la copia de Microsoft Store, About dice **Updates come from the Microsoft Store** en lugar de los botones de actualización: Microsoft Store actualiza la app y las herramientas de descarga. Consulta [las preguntas frecuentes](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Data management
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Muestra lo que se guarda de doce tipos de datos: grabaciones, publicaciones guardadas, chat y regalos de lives, clips, exportaciones, entradas de actividad, historial de seguidores, muestras de publicaciones, seguidores que ya no aparecen, espectadores recordados, archivos temporales y registros.

1. Marca un tipo y di qué antigüedad puede alcanzar. Hay un límite de tamaño disponible para las grabaciones.
2. **Would be removed** muestra exactamente lo que seleccionan las reglas, para todas las cuentas o una.
3. **Clean up now** las ejecuta. Los archivos van a la Papelera de reciclaje; los archivos temporales, los registros y las entradas de la base de datos se borran definitivamente.
4. **Automatic clean-up** ejecuta tus reglas guardadas unas cuantas veces al día. Está desactivada hasta que la actives.

Los archivos que se están escribiendo nunca se tocan.

**Keep for ever.** Marca una grabación como **Keep for ever** en la página Recordings. Ninguna limpieza la quita, ni el chat y los regalos de su live, ni una imagen hecha a partir de ella; la vista previa dice cuántas se conservaron. Las grabaciones conservadas tampoco cuentan para el límite de tamaño, así que conservar una nunca desplaza a otra. Si no se puede leer la lista de grabaciones conservadas, o no se puede leer una carpeta hasta el final, la limpieza no quita nada de ella esa vez.

**Borrar a una persona.** Cuando un espectador te pide que quites lo que la app ha guardado sobre él, haz clic derecho en él → **Erase this person's data…**. El cuadro cuenta lo que se guarda y luego lo borra definitivamente de la base de datos, de sus copias diarias, de las copias que dejó en Backups una importación desde otro PC, y de los registros de chat, y deja las líneas de todos los demás como estaban. Lo que no puede borrar y cómo funciona la lista de no guardar están en las [preguntas frecuentes](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Tray icon
El icono cambia con el estado:

| State | Badge |
|---|---|
| Alguien está en directo | punto rojo |
| Grabando | punto rojo con el centro blanco |
| En pausa | ámbar |
| Sin conexión (TikTok inaccesible) | gris |
| No molestar | violeta |

Clic derecho en él para **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** y **Quit**. Un clic en el icono muestra u oculta la ventana.

**Language** abre la lista de idiomas, con el que está en uso marcado y English primero. Es la forma más rápida de volver si la app está en un idioma que no puedes leer: consulta [Language](#language).

Por defecto, cerrar la ventana cierra la app. Para mantenerla en marcha en la bandeja, activa Settings → General → **Close button hides to tray**.

## Keyboard shortcuts
| Keys | Action |
|---|---|
| `Ctrl+K` | Ir a cualquier cuenta, espectador, seguidor, página o acción |
| `Ctrl+1` … `Ctrl+9` | El menú de arriba abajo: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Comprobar ahora todas las cuentas |
| `Ctrl+M` | Marcar este momento en un live |
| `Enter` | Abrir la fila seleccionada |
| `Del` | En la página Recordings: borrar la grabación seleccionada |
| `Space`, `Left`, `Right` | En Replay: reproducir o pausar, atrás o adelante 10 segundos |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Captura de pantalla, grabar, guardar los últimos 30 segundos, modo presentación |
| `Ctrl+W` | Ocultar la ventana |
| `Esc` | Cerrar una ventana de Replay o de perfil |

El número de una página que has ocultado no hace nada; los demás números siguen como están.

## Signing in to TikTok (optional)

Todo funciona sin iniciar sesión. Si quieres que Browse muestre lo que puede ver tu propia cuenta, ve a **Settings → TikTok account** y pulsa **Sign in to TikTok**. Inicias sesión en la propia página de TikTok; TT HostKit nunca ve tu contraseña. **Sign out** olvida la sesión. **Use my sign-in for checks** hace que las descargas y las comprobaciones usen tu sesión; está desactivado por defecto.

## What the numbers do and do not cover

1. **Solo lo que la app vio.** Todo viene de lives a los que la app estuvo conectada. Falta todo lo anterior a su entrada o mientras estuvo desconectada.
2. **Los ingresos son estimaciones:** diamantes multiplicados por el valor que fijaste. El pago de TikTok es distinto. Income by month y lo que te llevas a casa son la misma estimación, sumada.
3. **Los espectadores silenciosos** no los puede listar ninguna herramienta. La app ve a las personas que TikTok informa: las que chatean, regalan, dan like, siguen, comparten, entran o aparecen en la clasificación.
4. **Las listas de seguidores son parciales en cuentas grandes.** TikTok entrega solo una parte de una lista grande, así que nadie se marca como "no longer listed" salvo que haya vuelto casi toda la lista.
5. **Los lives más antiguos tienen menos datos.** Las puntuaciones de batalla se guardan desde la 1.4.0; los puntos de varios invitados, la clasificación de TikTok, los compartidos, los likes por persona y las personas que solo miraron, desde la 1.5.0.
6. **Las comprobaciones se hacen con un temporizador,** así que una alerta puede llegar uno o dos minutos después de que algo ocurra.
7. **Las cifras que importaste de TikTok Studio** son de TikTok, no de la app. Se marcan como importadas y no se comprueban.

## Other people's data

La app guarda lo que otras personas hicieron en lives públicos: sus nombres, comentarios y regalos, y las grabaciones en las que aparecen. Se queda en tu PC salvo que lo envíes a algún sitio. Conviene saber algunas cosas:

1. **Las grabaciones de otras personas son responsabilidad tuya.** Que puedas grabar, conservar o publicar el live de otra persona depende de la ley de donde estés y de sus derechos. Pregunta antes de publicar el live de otra persona, y borra una grabación cuando te lo pida.
2. **Un espectador puede pedir que lo quites.** **Erase this person's data…** borra lo que la app guardó sobre él. No puede sacarlo de una grabación, un clip, una captura o un archivo que ya exportaste; borra esos archivos si lo muestran.
3. **Lo que compartes lleva sus nombres.** Un informe de un live, una lista de agradecimientos, una alerta de Discord o Telegram y un archivo hecho para pasar a otro PC contienen nombres de espectadores, y algunos contienen sus palabras. Envíalos solo a quienes deban verlos.
4. **Los ayudantes ven lo que ves tú.** Cualquiera a quien emparejes con la app del teléfono puede leer el chat, los regalos y los seguidores guardados. Consulta [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
