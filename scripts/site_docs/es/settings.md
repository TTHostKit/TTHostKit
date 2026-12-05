# Referencia de ajustes

Todos los ajustes están en la página **Settings** y se guardan al cambiarlos. Esta página se genera a partir de `tthostkit/settings_schema.py`.

Los ajustes **por cuenta** se pueden cambiar para una sola cuenta en **Accounts → Overrides**. **Reinicio** significa que el cambio se aplica al reiniciar la app.

## General

| Setting | Predeterminado | Notas |
|---|---|---|
| Language | auto | El idioma de la app. El botón English que está a su lado siempre vuelve al inglés. |
| Theme | Dark | Colores oscuros o claros. 'Follow Windows' usa el ajuste de tu Windows. |
| Sidebar | Pinned open | Pinned mantiene el menú abierto. Auto-hide lo reduce a iconos y lo abre al apuntar con el ratón. |
| Sidebar side | Follow the language | Pone el menú a la izquierda o a la derecha. 'Follow the language' lo pone a la derecha en árabe y urdu, y a la izquierda en los demás. |
| Back and Forward bar | On | Muestra de dónde vienes, con Back y Forward arriba a la derecha. Alt+Izquierda, Alt+Derecha y los botones laterales del ratón también funcionan. |
| Start with Windows | On | Abre TT HostKit automáticamente al iniciar sesión en Windows, para que no te pierdas ningún live. |
| Start minimised to tray | On | Cuando arranca con Windows, espera en silencio en la bandeja en lugar de abrir una ventana. |
| Close button hides to tray | Off | On: la X oculta la ventana en el icono de la bandeja y sigue vigilando. Off: la X cierra la app por completo. |
| Ask before quitting | Off | Pregunta '¿Seguro?' antes de salir, para que no dejes de vigilar por accidente. |
| Log level | Info | Cuánto detalle va a la página Logs. Déjalo en Info salvo que vayas a informar de un problema. |
| Browse | On | Muestra Browse en el menú. Desactívalo si nunca miras TikTok dentro de la app; no se borra nada. |
| Analytics | On | Muestra Analytics en el menú. Desactívalo si solo grabas lives; no se borra nada. |
| Search | On | Muestra Search en el menú. Desactívalo si nunca buscas chats ni personas; no se borra nada. |
| Activity | On | Muestra Activity en el menú. Desactívalo si no lees la lista de eventos; se siguen guardando. |
| Recordings | On | Muestra Recordings en el menú. Desactívalo si no grabas lives; los archivos ya guardados se quedan. |
| Live co-pilot | On | Muestra los botones Co-pilot en Analytics y en el visor del live. Desactívalo si nunca sales en directo; no se borra nada. |

## Monitoring

| Setting | Predeterminado | Notas |
|---|---|---|
| Profile check interval | 900 s | Cada cuánto se revisa el perfil de cada persona por nuevos seguidores y cambios de nombre, biografía y foto. _(por cuenta)_ |
| Posts check interval | 1200 s | Cada cuánto se buscan vídeos y publicaciones de fotos nuevos. _(por cuenta)_ |
| Stories check interval | 1800 s | Cada cuánto se buscan historias nuevas. Las historias desaparecen a las 24 horas, así que cada 30 minutos basta. _(por cuenta)_ |
| Follower / following list interval | 86400 s | Cada cuánto se vuelven a leer las listas de seguidores y seguidos. Son grandes, así que una vez al día es razonable. _(por cuenta)_ |
| Live check interval | 60 s | Cada cuánto se comprueba si alguien ha salido en directo. Menos tiempo da alertas más rápidas, pero más tráfico. _(por cuenta)_ |
| Check more often near usual live times | On | A la hora del día en que una cuenta suele salir en directo, las comprobaciones se hacen el doble de seguido (nunca por debajo de 30 segundos). _(por cuenta)_ |
| Jitter | 20 % | Añade un poco de azar a la hora de cada comprobación para que la app se parezca menos a un robot. |
| Stagger between accounts | 8 s | Reparte las primeras comprobaciones al arrancar la app, en lugar de comprobar a todos a la vez. |
| Concurrent requests | 3 | Cuántas comprobaciones pueden ejecutarse a la vez. Menos es más suave para tu conexión. |
| Request timeout | 30 s | Cuánto se espera la respuesta de TikTok antes de rendirse con esa comprobación. |
| Backoff base | 60 s | Tras una comprobación fallida, espera este tiempo antes de volver a intentarlo. La espera se duplica cada vez que falla. |
| Backoff ceiling | 600 s | Lo máximo que la app esperará entre reintentos cuando algo sigue fallando. |
| Alert after consecutive failures | 5 | Te avisa cuando una cuenta ha fallado tantas comprobaciones seguidas. |
| Follower milestone step | 1000 | Avisa cuando los seguidores superan un número redondo, por ejemplo cada 1.000. Pon 0 para desactivarlo. _(por cuenta)_ |
| Minimum gap between history points | 600 s | Cada cuánto se guarda un punto en el gráfico de seguidores cuando nada ha cambiado. Los cambios se guardan siempre. |

## Live

| Setting | Predeterminado | Notas |
|---|---|---|
| Auto-connect to live chat | On | Cuando alguien sale en directo, entra en silencio al chat (sin iniciar sesión) para guardar comentarios, regalos e invitados. _(por cuenta)_ |
| Auto-open live viewer | Off | Abre la ventana del visor del live automáticamente en cuanto alguien sale en directo. _(por cuenta)_ |
| Auto-record lives | Off | Graba cada live en un archivo de vídeo de tu PC automáticamente. _(por cuenta)_ |
| Viewer starts muted | On | El visor del live se abre sin sonido. Haz clic en el altavoz para activarlo. |
| Viewer volume | 60 % | Volumen inicial del visor del live. |
| Stream quality | Best available | Calidad de vídeo para ver y grabar. Una calidad menor usa menos internet y menos espacio en disco. |
| Save chat logs | On | Guarda una copia del chat, los regalos y los invitados de cada live para que puedas leerlos después. _(por cuenta)_ |
| Log viewer joins | Off | También registra a todos los que entran en el live. Sirve para localizar personas, pero hace los registros mucho más grandes. |
| Chat lines kept in viewer | 2000 | Cuántos mensajes de chat mantiene el visor en pantalla. Los más antiguos se desplazan y desaparecen. |
| Reconnect attempts | 5 | Si la conexión con el live se corta mientras la persona sigue en directo, intenta reconectar este número de veces. |
| End-of-live grace | 90 s | Tras cortarse la conexión, espera este tiempo antes de decidir que el live ha terminado de verdad. |
| Chat keywords to alert on | auto | Palabras o nombres que escuchar en los chats de los lives, separados por comas. Recibes una alerta cuando se dice uno. _(por cuenta)_ |
| Keyword alert cooldown | 120 s | Tras una alerta de palabra clave, no avisa de la misma palabra en el mismo live durante este tiempo. |
| ffmpeg | auto | La herramienta gratuita que graba los lives. Déjalo vacío y la app la encuentra por ti. |
| Recordings to keep per account | 0 recordings | Solo se conservan las grabaciones más recientes de cada cuenta; las más antiguas van a la Papelera de reciclaje. 0 las conserva todas. _(por cuenta)_ |
| Make recordings smaller | Off: keep as recorded | Cuando termina un live, vuelve a codificar la grabación para que ocupe menos. Usa el procesador del PC durante un rato. _(por cuenta)_ |
| Custom: quality number | 29 | Para Custom. 18 es casi igual a lo grabado, 40 es muy pequeño y borroso. De 26 a 32 va bien para la mayoría de los lives. _(por cuenta)_ |
| Custom: picture size | Keep the size | Para Custom. Reduce el tamaño de la imagen, que es lo que más espacio ahorra. _(por cuenta)_ |
| Encode with | H.265: smallest | H.265 da el archivo más pequeño. H.264 es más grande, pero se reproduce en todo, incluidos teléfonos y editores antiguos. |
| Recording format | MP4 (remux after) | Tipo de archivo de las grabaciones. MP4 se reproduce en todas partes. TS es el archivo en bruto y el más seguro si el PC se cuelga. |
| Maximum recording length | 6.0 h | Detiene una grabación tras este tiempo, para que un live olvidado no llene tu disco. _(por cuenta)_ |
| Stop recording below free space | 5.0 GB | Detiene la grabación si tu disco se acerca tanto a estar lleno. |
| Warn when free space is below | 10.0 GB | El estado de la grabación avisa cuando el disco de las grabaciones tiene menos espacio libre que esto, antes de que la grabación tenga que detenerse. |

## Guests & audience

| Setting | Predeterminado | Notas |
|---|---|---|
| Detect guests in watched rooms | On | Muestra en pantalla quién se une al host en los lives con varios invitados. _(por cuenta)_ |
| Alert on every guest | Off | Alerta por cada invitado. Off: avisa solo cuando alguien a quien vigilas se une como invitado. |
| Resolve guest names | On | Pone nombre a los invitados cruzándolos con personas vistas en el chat o en lives anteriores. |
| Audience spotting | On | Vigila los chats de los lives en busca de las personas que te importan y te avisa cuando aparecen. |
| Spot watched accounts in audiences | On | También detecta las cuentas de tu lista Accounts cuando aparecen en el live de otra persona. |
| Extra people to spot | auto | Otros @usuarios que buscar en los lives, separados por comas. No hace falta que los vigiles. |
| Spot alert cooldown per person/room | 1800 s | Tras detectar a alguien, espera este tiempo antes de volver a avisar de esa persona en el mismo live. |

## Followers & following

| Setting | Predeterminado | Notas |
|---|---|---|
| Cache follower and following lists | On | Guarda una copia de quién sigue a cada cuenta y a quién sigue, para que puedas buscar y ver los cambios. _(por cuenta)_ |
| Cache followers | On | Incluye la lista de personas que la siguen. _(por cuenta)_ |
| Cache following | On | Incluye la lista de personas a las que sigue. _(por cuenta)_ |
| Most people kept per list | 20000 | Deja de leer una lista al llegar a este número de personas. Las listas enormes tardan mucho y requieren muchas peticiones. _(por cuenta)_ |
| Pause between pages | 1.5 s | Pausa corta entre cada página de una lista, para no golpear TikTok demasiado rápido. |

## Insights & clips

| Setting | Predeterminado | Notas |
|---|---|---|
| Value of one diamond | 0.005 | Más o menos lo que gana un diamante de regalo, usado para la estimación de ingresos. Los pagos reales varían. _(por cuenta)_ |
| Currency symbol | $ | El símbolo de dinero que se muestra junto a las estimaciones de ingresos. _(por cuenta)_ |
| Clip lead-in | 15 s | Cuánto vídeo se conserva antes de un momento destacado al crear un clip. |
| Clip lead-out | 20 s | Cuánto vídeo se conserva después de un momento destacado al crear un clip. |
| Clip export | Instant, lossless | Instant es rápido y mantiene la calidad completa, pero puede empezar un segundo antes. Frame-accurate es exacto pero más lento. |
| Chat subtitle display time | 4.0 s | Cuánto tiempo permanece en pantalla cada mensaje de chat en los subtítulos de chat exportados. |
| Gone quiet after | 3 lives | Un gran aportador se marca como 'gone quiet' tras faltar a este número de tus lives seguidos. |
| Follower attribution window | 172800 s | Un seguidor nuevo o perdido se atribuye al último live o publicación dentro de este tiempo anterior. |
| Highlight reel length | 60 s | Aproximadamente cuánto debe durar la película de momentos destacados automática. |
| Captions on reel moments | On | Muestra un subtítulo corto en cada momento de la película, como 'Gift burst'. |
| Vertical reel (9:16) | On | Hace la película vertical (9:16) para TikTok, Reels y Shorts. Off mantiene la forma de la grabación. |

## Goals & reports

| Setting | Predeterminado | Notas |
|---|---|---|
| Monthly diamond goal | 0 | Analytics muestra tu ritmo frente a ella. 0 = sin meta. Cada cuenta puede tener la suya. _(por cuenta)_ |
| Monthly follower goal | 0 | Seguidores nuevos que ganar en un mes. 0 = sin meta. Cada cuenta puede tener la suya. _(por cuenta)_ |
| Make a monthly report | On | A principios de cada mes, se guarda un informe de una página del mes anterior para cada host que salió en directo. |
| Tell me about unusual lives | On | Tras un live: un récord, un gran regalador que vuelve tras una pausa, o un live muy por debajo de lo habitual. |
| Raise the live goal when it is reached | Off | La meta del co-pilot sube el paso indicado abajo cada vez que la alcanzas. _(por cuenta)_ |
| Raise it by | 25 % | Cuánto más alta es la siguiente meta. _(por cuenta)_ |
| Never raise it past | 0 | 0 = sin límite. _(por cuenta)_ |
| Show take-home money | Off | Añade lo que te queda tras la parte de la plataforma y la comisión de tu agencia, junto al valor estimado. _(por cuenta)_ |
| Platform's share | 0.0 % | La parte del valor de un diamante que se queda la plataforma. 0 si el valor de tu diamante ya es lo que recibes. _(por cuenta)_ |
| Agency's fee | 0.0 % | Se descuenta de lo que queda tras la parte de la plataforma. _(por cuenta)_ |
| Show the forecast | On | Una estimación de diamantes para las horas que planeas, en Analytics → Overview. |
| Hours I plan to go live | 10.0 h | La previsión es para este número de horas. _(por cuenta)_ |
| Base it on my last | 12 lives | Cuántos lives recientes usa la estimación. |
| Ideal length: lives needed | 2 lives | Un tramo de un live se evalúa una vez que al menos este número de lives duraron tanto. |
| Ideal length: tailing off means | 40 % | El ritmo ha decaído cuando se mantiene por debajo de esta parte de tu mejor tramo. |
| Hosts side by side: measures | auto | Déjalo vacío para todas. Elige entre: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | El @usuario de otro host que esta app vigila. Vacío = el host vigilado con el que compartes más espectadores. _(por cuenta)_ |
| Posts: a live counts as following if within | 24 h | Horas entre una publicación y el inicio del siguiente live. |
| Posts: compare with my last | 10 lives | Lo habitual en ti es el ritmo mediano de este número de lives anteriores. |
| Posts: a gap needs at least | 2 posts | Un intervalo entre publicar y salir en directo solo se llama el mejor con este número de publicaciones. |
| Posts: your usual needs at least | 5 posts | Una publicación se llama por encima o por debajo de lo habitual solo cuando al menos este número de otras publicaciones tiene una lectura a la misma edad. |
| Posts: a best day or hour needs at least | 3 posts | Un día o una hora solo se nombra como el mejor momento para publicar cuando tiene al menos este número de publicaciones. |
| Posts: taking off means | 3.0 times usual | Una publicación reciente despega cuando sus visualizaciones alcanzan este número de veces lo habitual de la cuenta a la misma edad. Menos avisa más a menudo. _(por cuenta)_ |
| Best times: diamonds per viewer hour | On | Añade esta medida al mapa de calor de Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Se copia al portapapeles para que lo envíes tú. Puedes usar {name}, {username}, {host} y {days}. _(por cuenta)_ |

## Live helpers

| Setting | Predeterminado | Notas |
|---|---|---|
| Warn when the room is emptying | On | El co-pilot avisa cuando los espectadores o el chat caen rápido. |
| Warn at a fall of | 30 % | Qué tamaño de caída de espectadores o chat cuenta como bajada. |
| Measured over | 120 s | El tiempo durante el que se mide la caída. |
| Then stay quiet for | 300 s | Para que una misma bajada no avise una y otra vez. |
| Watch | Viewers and chat | Si vigilar el número de espectadores, el ritmo del chat o ambos. |
| Tell me when a top supporter arrives | On | Se muestra en el co-pilot cuando alguien de los segmentos de abajo entra en tu live. |
| Which supporters | Whale, Regular | Segmentos de Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Un sonido cuando llega un gran aportador, reproducido en este PC. |
| Show the battle gap | On | Bajo la barra de batalla: la diferencia, a qué ritmo puntúa cada lado y lo que necesitas para empatar. |
| Highlight the last | 30 s | Los segundos finales de una batalla se resaltan. |
| Scoring rate measured over | 30 s | Los ritmos de puntuación bajo la barra de batalla se promedian durante este tiempo. |
| Hide repeated messages | On | Un mensaje repetido demasiadas veces se deja fuera de las listas del co-pilot. |
| Repeated at least | 3 times | Cuántas veces debe aparecer el mismo mensaje antes de ocultarlo. |
| Within | 60 s | Las repeticiones deben ocurrir dentro de este tiempo. |
| My warn words | auto | Tu propia lista. El co-pilot marca un comentario que contenga una de ellas. No dice nada sobre las normas de TikTok. |
| Moderator view | Off | El co-pilot sin cifras de dinero, para quien ayuda en la sala. |
| Panels to show | alerts, questions, returning, first, goal | Cualquiera de: alerts, questions, returning, first, goal. |
| Digest after every live | On | Mejores momentos, mayores caídas de espectadores, nuevos grandes regaladores y algunas sugerencias, guardados al terminar un live. |
| Top moments to list | 5 | Cuántos de los mejores momentos del live enumera el resumen. |
| Drop-offs to list | 3 | Cuántas de las mayores caídas de espectadores enumera el resumen. |
| A drop-off is a fall of | 20 % | Espectadores que caen esta parte de un minuto al siguiente. |
| Top gifters to check for new faces | 5 | El resumen nombra a cualquier recién llegado entre este número de grandes regaladores. |
| Overlays for OBS | Off | Sirve cinco páginas de fuente de navegador solo en este PC: barra de meta, ranking de regaladores, regalos recientes, resultados de encuesta y ganador del sorteo. _(reinicio)_ |
| Port | 8765 | Las páginas están en http://127.0.0.1:<port>/ en este PC. _(reinicio)_ |
| Leaderboard rows | 5 | Cuántos regaladores muestra el overlay del ranking. |
| Recent gifts shown | 6 | Cuántos de los últimos regalos muestra el overlay de regalos recientes. |
| Gift-tier triggers | Off | Escribe una línea en Triggers/events.jsonl y en el servidor de overlays cuando un regalo alcanza un nivel, para otras herramientas. |
| Tiers (diamonds) | 100, 1000, 5000 | Un regalo activa el nivel más alto que alcanza. |
| Remind me before a planned live | 15 min | Una alerta con este tiempo de antelación a un hueco de tu plan semanal (co-pilot → Before you go live). 0 = sin recordatorios. |
| Speak alerts during a live | Off | Mientras el co-pilot está abierto en un live, el PC dice los eventos elegidos abajo. No se envía nada al live. |
| Mute voice alerts for now | Off | Silencia la voz y los sonidos sin cambiar tus elecciones. El botón del altavoz en el co-pilot hace lo mismo. |
| A gift arrives | Say it | Qué ocurre cuando llega un regalo igual o mayor que el tamaño de abajo: se dicen quién lo envía y su nombre, o suena un sonido corto. |
| Only gifts worth at least | 100 diamonds | Los regalos más pequeños quedan en silencio, para que una lluvia de rosas no te tape la voz. |
| A top supporter arrives | Say it | Cuando alguien de tus segmentos elegidos (Supporter arrives, arriba) se une: 'Maya is here', o un sonido corto. |
| A new follower | Nothing | Cuando alguien te sigue durante el live. Desactivado por defecto: en un live movido es mucho hablar. |
| A question in chat | Nothing | Cuando un comentario termina en signo de interrogación, se lee en voz alta. Desactivado por defecto. |
| Voice volume | 80 % | Lo alta que suena la voz. Los sonidos usan el volumen de tu sistema. |
| Voice speed | 0 | 0 es la velocidad normal de la voz. Menos es más lento, más es más rápido. |
| Voice | auto | El nombre de una voz instalada. Vacío = la predeterminada de tu sistema. Elige de una lista en Voice alerts del co-pilot. |
| Pause between lines | 1.5 s | Silencio tras cada línea hablada, para que las alertas nunca se pisen. |
| Lines that may wait | 5 | Cuando hay más líneas que esto en espera, se descarta la más antigua, para que una tormenta de regalos no hable durante minutos. |

## Live co-pilot

| Setting | Predeterminado | Notas |
|---|---|---|
| Goal | Diamonds | Lo que cuenta la barra de progreso de la ventana del co-pilot durante un live. |
| Goal target | 1000 | El número que quieres alcanzar en un live. 0 oculta la barra de meta. |
| Question stays open for | 180 s | Cuánto tiempo permanece en el co-pilot una pregunta sin responder antes de desaparecer. |
| Window opacity | 92 % | Cuánto se transparenta la ventana del co-pilot, para que puedas dejarla sobre otras apps. |
| Text size | 13 px | Tamaño del texto en la ventana del co-pilot. |
| Open when my account goes live | Off | Abre el co-pilot automáticamente cuando la cuenta indicada abajo sale en directo. |
| My account | auto | Tu propio @usuario. El co-pilot trata esta cuenta como el host. |

## Weekly digest

| Setting | Predeterminado | Notas |
|---|---|---|
| Make a weekly digest | On | Una vez por semana, crea un resumen de una página con el crecimiento, el mejor live, los grandes aportadores y la mejor hora. |
| Day | Monday | Qué día se crea el resumen semanal. |
| Time | 09:00 | A qué hora del día se crea el resumen semanal. |
| Send headline to phone | On | También envía las cifras principales a tu teléfono, si las alertas del teléfono están activadas. |
| Open the digest when it is ready | Off | Abre la página del resumen en tu navegador en cuanto se crea. |

## Posts

| Setting | Predeterminado | Notas |
|---|---|---|
| Track posts | On | Vigila los vídeos y las publicaciones de fotos nuevos. _(por cuenta)_ |
| Auto-download new posts | On | Guarda cada publicación nueva en tu PC en cuanto aparece. _(por cuenta)_ |
| Download existing posts at first check | Off | También guarda las publicaciones que ya estaban cuando añadiste la cuenta. _(por cuenta)_ |
| Track stories | On | Vigila las historias nuevas. _(por cuenta)_ |
| Auto-download stories | On | Guarda las historias en tu PC antes de que desaparezcan a las 24 horas. _(por cuenta)_ |
| Posts examined per check | 30 | Cuántas de las publicaciones más nuevas se miran en cada comprobación. 30 es de sobra salvo que alguien publique mucho. |
| yt-dlp format | bv*+ba/b | Avanzado: qué calidad de vídeo elige el descargador. Déjalo como está salvo que sepas que necesitas cambiarlo. |
| gallery-dl fallback for photo posts | On | Usa una segunda herramienta de descarga para las presentaciones de fotos cuando la primera no puede. |
| Download timeout | 600 s | Abandona una descarga si tarda más que esto. |
| Download sub-folder | {handle} | Cómo se ordenan las descargas en carpetas, por ejemplo una carpeta por cuenta. |
| Latest posts shown for an account | 12 posts | Cuántas publicaciones muestra al principio el Overview de una cuenta. Más añade otras tantas. Cada cuenta puede tener la suya. _(por cuenta)_ |
| Track post performance | On | Registra las visualizaciones y los me gusta de cada publicación reciente a lo largo del tiempo, para ver lo rápido que creció. _(por cuenta)_ |
| Sample views and likes every | 3600 s | Cada cuánto se anotan las visualizaciones y los me gusta. Se leen durante la comprobación normal de publicaciones. _(por cuenta)_ |
| Track each post for | 14 days | Las publicaciones más antiguas que esto ya no se muestrean. |

## Notifications

| Setting | Predeterminado | Notas |
|---|---|---|
| Alerts on | On | Off: sin ventanas emergentes ni alertas en el teléfono. Cada cuenta se puede desactivar por separado; su actividad se sigue registrando. _(por cuenta)_ |
| Windows toasts | On | Muestra notificaciones emergentes en este PC. |
| Toast sound | On | Reproduce un sonido con cada ventana emergente. |
| Which sound | Windows default | El sonido que reproduce una alerta. Cada cuenta puede tener el suyo, para saber quién es sin mirar. _(por cuenta)_ |
| My own sound file | auto | Un archivo .wav que reproducir cuando se elige 'My own sound file'. Cada cuenta puede tener el suyo. _(por cuenta)_ |
| ntfy push to phone | Off | Envía alertas a tu teléfono con la app gratuita ntfy. Escanea el código QR de arriba para configurarlo. |
| ntfy server | https://ntfy.sh | El servicio ntfy que usar. Déjalo en ntfy.sh salvo que tengas el tuyo. |
| ntfy topic | auto | El nombre de tu canal privado para las alertas del teléfono. Quien lo conozca puede leerlas, así que mantenlo en secreto. |
| ntfy access token | auto | Solo hace falta si tienes tu propio servidor ntfy protegido con contraseña. |
| Attach cover/avatar images | On | Añade la foto de perfil o la portada del vídeo a las alertas del teléfono. |
| Discord alerts for a team | Off | Envía las alertas marcadas en Events a un canal de Discord. Todos los de ese canal pueden leerlas. |
| Discord webhook link | auto | Pega el enlace del webhook de los ajustes del canal (Integrations, Webhooks). Mantenlo privado: permite a cualquiera publicar allí. |
| Telegram alerts for a team | Off | Envía las alertas marcadas en Events a un chat de Telegram mediante tu propio bot. Todos los de ese chat pueden leerlas. |
| Telegram bot token | auto | El token que te dio BotFather para tu bot. Mantenlo privado: permite a cualquiera enviar como el bot. |
| Telegram chat ID | auto | El número del chat o grupo donde publica el bot (el de un grupo empieza por -), o un @nombredecanal público. |
| Do not disturb | Off | Silencia todas las alertas. Todo se sigue registrando en Activity. |
| Quiet hours | Off | Activa las horas de silencio, por ejemplo por la noche. |
| Quiet from | 23:00 | Cuándo empiezan las horas de silencio. |
| Quiet until | 07:30 | Cuándo terminan las horas de silencio. |
| During quiet hours | Deliver silently | Qué ocurre durante las horas de silencio: las alertas llegan en silencio, se retienen, o solo pasan los lives. |
| Toast 'Mute' button duration | 60 min | Cuánto tiempo silencia las alertas el botón Mute de una ventana emergente. |

### Notificaciones por evento

| Evento | Windows toast | Teléfono (ntfy) | Prioridad ntfy |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| Setting | Predeterminado | Notas |
|---|---|---|
| Phone app | Off | Sirve un TT HostKit del tamaño de un teléfono a los teléfonos que vinculas escaneando un código. Solo en tu propio Wi-Fi; desactivado por defecto. |
| Let the phone make changes | On | On: un teléfono vinculado puede pausar, comprobar, grabar y añadir cuentas. Off: solo puede mirar. Nunca puede borrar. |
| Port | 8787 | El puerto en el que se sirve la app del teléfono. Windows puede pedir una vez permiso para usarlo en redes privadas: di que sí. |
| Pairing key | auto | El secreto dentro del código de vinculación. Cualquiera en tu Wi-Fi que lo tenga puede abrir la app del teléfono, así que mantenlo privado. |
| Show notes about viewers in the phone app | Off | On: las notas sobre espectadores se ven en la app del teléfono para todos los vinculados. Off: solo están en este PC. |
| View-only people may write notes | Off | On: las personas de solo mirar también pueden escribir notas sobre espectadores y notas de traspaso. Siguen sin poder cambiar nada más. |

## Capture

| Setting | Predeterminado | Notas |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Funciona en todas las ventanas de la app. Vacío = sin atajo. |
| Copy each screenshot to the clipboard | On | Lista para pegar en un chat o en un editor. |
| Screenshots folder | auto | Vacío = <data>/Screenshots. Dentro, una carpeta por cuenta. |
| Record shortcut | Ctrl+Shift+R | Inicia y detiene una grabación de la ventana que está delante. Vacío = sin atajo. |
| Record sound | On | Lo que reproduce el PC (el live o la repetición tal como la oyes) entra en la grabación. |
| Recording shape | As the window | Una forma fija ajusta la ventana dentro de ese marco. |
| Save the last | 30 s | Cuánto de un live recorta el atajo 'Save the last seconds' de la grabación que está en marcha. |
| Save the last seconds shortcut | Ctrl+Shift+L | Vacío = sin atajo. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | La forma de las tarjetas para compartir y de las tarjetas animadas. |
| Show the TikTok safe-zone guide | Off | Marca dónde están los botones y el texto propios de TikTok, en el modo presentación y en las vistas previas de tarjetas. Nunca en un archivo guardado. |
| Presentation mode shortcut | Ctrl+Shift+P | Vacío = sin atajo. Esc siempre sale del modo presentación. |
| Text size in presentation mode | 125 % | Un texto más grande se lee mejor en un teléfono. 100 % es el tamaño normal. |
| Stamp captures with the brand | On | Añade una tira fina con la foto del host, su nombre de usuario y tu crédito bajo las capturas, las imágenes de paneles y las grabaciones de ese host. _(por cuenta)_ |
| Brand colour | #7C6CFF | Un color como #RRGGBB. Se usa en las tarjetas y en el sello. _(por cuenta)_ |
| Second brand colour | #22D3EE | Un color como #RRGGBB. _(por cuenta)_ |
| Editor's credit | auto | Por ejemplo: Edit by @tunombre. Se muestra pequeño en las tarjetas y en el sello. _(por cuenta)_ |
| Hashtags for captions | #tiktoklive #live | Se añaden a cada texto redactado. _(por cuenta)_ |

## TikTok account

| Setting | Predeterminado | Notas |
|---|---|---|
| Use my sign-in for checks | Off | Permite que las comprobaciones y las descargas vean lo que ve tu cuenta. Off es lo más seguro: TikTok puede limitar las cuentas usadas por herramientas. |

## Network

| Setting | Predeterminado | Notas |
|---|---|---|
| Proxy | auto | Déjalo vacío si tu VPN cubre todo el PC. Rellénalo solo si usas una app de proxy. _(reinicio)_ |
| Browser impersonation | Chrome | Qué navegador finge ser la app cuando habla con TikTok. Chrome funciona mejor. |
| Pause checks while offline | On | Si no se puede llegar a TikTok (por ejemplo, la VPN está apagada), pausa las comprobaciones en lugar de acumular errores. |
| Offline retry | 20 s | Sin conexión, cada cuánto se prueba si TikTok vuelve a estar accesible. |

## Storage

| Setting | Predeterminado | Notas |
|---|---|---|
| Data folder | auto | Carpeta principal de los datos de la app. Déjalo vacío para la ubicación estándar de Windows. _(reinicio)_ |
| Downloads folder | auto | Dónde van las publicaciones y las historias guardadas. Déjalo vacío para mantenerlas en la carpeta de datos. _(reinicio)_ |
| Recordings folder | auto | Dónde van los lives grabados. Elige un disco grande si grabas mucho. _(reinicio)_ |
| Chat logs folder | auto | Dónde van los chats de los lives guardados. _(reinicio)_ |
| Keep logs for | 14 days | Los archivos de registro antiguos se borran pasados tantos días. |
| Keep cache for | 30 days | Los archivos temporales (imágenes, vistas previas) se limpian pasados tantos días. |
| Keep activity for | 365 days | Las entradas de Activity más antiguas que esto se eliminan. |
| Clean up automatically | Off | Aplica por sí sola las reglas de abajo unas veces al día. Off: nada de lo de abajo se elimina hasta que limpias a mano. |
| Keep recordings for | 0 days | Las grabaciones más antiguas que esto van a la Papelera de reciclaje. 0 las conserva para siempre. |
| Most space for recordings | 0 GB | Cuando las grabaciones ocupan más espacio que esto, se van primero las más antiguas. 0 significa sin límite. |
| Keep saved posts for | 0 days | Las publicaciones e historias guardadas más antiguas que esto van a la Papelera de reciclaje. 0 las conserva para siempre. |
| Keep chat and gifts of lives for | 0 days | Los lives más antiguos pierden su chat y sus regalos, así que salen de Replay, Search e Insights. 0 los conserva para siempre. |
| Keep clips for | 0 days | Los clips y las películas de momentos destacados más antiguos que esto van a la Papelera de reciclaje. 0 los conserva para siempre. |
| Keep exports for | 0 days | Los archivos exportados más antiguos que esto van a la Papelera de reciclaje. 0 los conserva para siempre. |
| Keep screenshots and app recordings for | 0 days | Las capturas, las grabaciones de la app y las tarjetas más antiguas que esto van a la Papelera de reciclaje. 0 las conserva para siempre. |
| Keep follower history for | 0 days | Los puntos del gráfico de seguidores más antiguos que esto se eliminan. 0 conserva todo el historial. |
| Keep post view samples for | 0 days | Las lecturas de visualizaciones de publicaciones más antiguas que esto se eliminan. 0 las conserva todas. |
| Keep "no longer listed" followers for | 0 days | Las personas que salieron de una lista de seguidores se olvidan pasado este tiempo. 0 las conserva para siempre. |
| Keep remembered viewers for | 0 days | Los espectadores que no se ven en un live durante este tiempo se olvidan. 0 los conserva para siempre. |

## Updates

| Setting | Predeterminado | Notas |
|---|---|---|
| Check GitHub for app updates | On | Busca una versión más nueva de TT HostKit una vez al día. |
| Install app updates automatically | Off | Instala las versiones nuevas por sí sola. Off: se te pregunta antes. Nunca actualiza durante una grabación. |
| Include pre-releases | Off | También ofrece versiones de prueba antes de que estén terminadas. Déjalo desactivado para más estabilidad. |
| Auto-update tools | On | Mantiene al día las herramientas de descarga. TikTok cambia a menudo, así que esto mantiene todo funcionando. |
| Check every | 24 h | Cada cuánto se buscan actualizaciones. |
| Update yt-dlp | On | Mantiene al día el descargador de vídeo. |
| Update gallery-dl | On | Mantiene al día el descargador de fotos. |
| Update TikTokLive | Within 7.x only | Mantiene al día la herramienta del chat del live. 'Within 7.x' evita cambios grandes que podrían romper funciones. |
