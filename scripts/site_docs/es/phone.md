# TT HostKit en tu teléfono

Hay dos cosas distintas, y puedes usar una o las dos. La [Parte 3](#part-3-privacy-when-a-team-uses-it) es para cuando otras personas ayudan con tus lives: quién puede ver qué y buenas prácticas para un equipo.

| | Alertas en el teléfono | App del teléfono |
|---|---|---|
| Qué es | Un mensaje en tu teléfono en el momento en que pasa algo | Un complemento de la app de tu PC: el propio TT HostKit, del tamaño de un teléfono, en cualquier navegador |
| Para qué sirve | "Nova está EN DIRECTO", publicaciones nuevas, una grabación terminada | Consultar cosas, repetir un live con su chat, regaladores, analíticas, iniciar una grabación |
| Dónde funciona | En cualquier sitio donde tu teléfono tenga internet | En casa, con el mismo Wi-Fi que tu PC |
| Qué necesita el teléfono | La app gratuita **ntfy** | Nada que instalar: solo un navegador. También sirve una tableta u otro ordenador |
| Qué necesita el PC | TT HostKit en marcha | TT HostKit en marcha |
| Se configura en | Settings → **Notifications** | Settings → **Phone app** |

El PC hace todo el trabajo en los dos casos. Si el PC está apagado o en suspensión, o TT HostKit está cerrado, no se comprueba nada y ninguna de las dos tiene nada que mostrar.

---

## Parte 1. Alertas en el teléfono

Las alertas se envían mediante **ntfy**, un servicio de notificaciones gratuito. Tu PC publica cada alerta en un canal privado, y la app ntfy de tu teléfono la muestra.

### Configúralo

1. En tu teléfono, instala **ntfy** desde Play Store (Android) o App Store (iPhone).
2. En tu PC, abre TT HostKit → **Settings** → **Notifications**. Arriba se muestra un código.
3. En la app ntfy, toca **+** y escanea el código. Si la cámara de tu teléfono abre una página web, toca **Subscribe** en esa página.
4. De vuelta en el PC, activa **ntfy push to phone**.
5. Pulsa **Send test to phone**. Tu teléfono debería vibrar en unos segundos.

### Míralo sin un teléfono

Settings → Notifications → **See it on a phone** muestra la pantalla de bloqueo de un teléfono con ejemplos de las alertas que enviarían tus interruptores, con las palabras de la propia app. No se envía nada. El aspecto exacto depende del teléfono; **Send test to phone** lo comprueba en uno real.

### Elige qué llega a tu teléfono

- **Qué eventos.** Settings → Notifications tiene una fila para cada tipo de evento, con un interruptor para el PC y otro para el teléfono.
- **Qué cuentas.** Abre una cuenta → sus propios ajustes → **Alerts on**, para silenciar una cuenta sin tocar las demás.
- **Cuándo.** **Quiet hours** retiene las alertas por la noche; **Do not disturb** retiene todo hasta que lo desactivas.
- **Con qué volumen.** Cada evento tiene una prioridad del 1 al 5. La app ntfy puede tratar de forma distinta las prioridades altas, por ejemplo dejándolas pasar por el no molestar de tu teléfono.

### Mantenlo privado

El nombre del canal es largo y aleatorio, y funciona como una contraseña: **quien lo conozca puede leer tus alertas**. No publiques una captura del código. Si puede haberse filtrado, pulsa **New topic** en Settings → Notifications y escanea el código nuevo.

Las alertas viajan por el servicio ntfy.sh en internet. Contienen lo que ves en la alerta: el nombre de la cuenta y lo que pasó. Si prefieres no usar un servicio público, ntfy se puede ejecutar en tu propio servidor; pon su dirección en **ntfy server**.

### Alertas en el teléfono: cuando algo va mal

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La prueba nunca llega | El teléfono no está suscrito a este canal | Escanea el código otra vez en la app ntfy y comprueba que el canal de la lista de la app coincide con el enlace que se muestra en el PC. |
| La prueba llega, las alertas reales no | El interruptor del teléfono de ese evento está desactivado, o las alertas de la cuenta están desactivadas | Settings → Notifications: activa la columna del teléfono de los eventos que quieras. Comprueba el **Alerts on** propio de la cuenta. |
| No llega nada a ciertas horas | Quiet hours o Do not disturb en TT HostKit | Settings → Notifications → **Quiet**. **Quiet**, al final de la barra lateral, muestra si Do not disturb está activado. |
| Las alertas llegan tarde en Android | El teléfono ahorra batería poniendo ntfy en reposo | Ajustes de Android → Apps → ntfy → Batería → **Sin restricciones**. En ntfy, los ajustes del canal también pueden usar "instant delivery". |
| Las alertas llegan sin sonido | Los ajustes de notificación del teléfono para ntfy | Ajustes del teléfono → Notificaciones → ntfy: permite el sonido. En ntfy, comprueba que el canal no esté silenciado. |
| No llega nada, y el PC muestra "ntfy failed" en Logs | El PC no puede llegar al servidor ntfy | Comprueba el internet del PC. Si usas una VPN o un proxy, comprueba que permite ntfy.sh. |
| Las alertas se detuvieron tras "New topic" | El teléfono sigue escuchando el canal antiguo | Escanea el código nuevo. Quita el canal antiguo en la app ntfy. |

---

## Parte 2. La app del teléfono

Actívala y tu teléfono podrá abrir TT HostKit en su navegador: sin tienda de apps, sin nada que instalar y sin enviar nada a internet. Tu teléfono habla solo con tu propio PC.

Es un **complemento** de la app de tu PC, no una app aparte con sus propios datos. El PC sigue haciendo la vigilancia, la grabación y el guardado; el complemento es una ventana hacia él. Como es una página web que sirve tu PC, **cualquier navegador moderno de tu red doméstica puede abrirla**: un teléfono, una tableta, un portátil u otro PC.

### Qué puedes hacer en ella

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Pestaña | Qué hay |
|---|---|
| **Home** | Quién está en directo ahora, con un reloj en marcha. Botones Check all, Pause y Quiet. Después, las mismas secciones que el Dashboard del PC, en el orden que elegiste allí con **Customise**: grabado y perdido, último live frente a lo habitual, esta semana, aportadores a quienes dar las gracias, espacio libre, tendencia de seguidores, actividad reciente. |
| **Accounts** | Todas las cuentas que vigilas. Abre una para ver su tendencia de seguidores, lives, últimas publicaciones y sus tres interruptores: vigilar, alertas, grabar cada live. Añade una cuenta con **+**. |
| **Replays** | Todos los lives guardados. Abre uno para **reproducir la grabación con su chat, regalos y batallas avanzando al compás**. Toca cualquier línea de chat, momento destacado o invitado para saltar allí en el vídeo. |
| **Insights** | Las analíticas del PC: resumen, metas, regalos, aportadores, a quién recuperar, momento de los regalos, batallas, qué funciona, mejor duración, cómo fue cada publicación, crecimiento de publicaciones, la mejor hora para publicar, la lista de agradecimientos, ingresos por mes, cifras importadas de TikTok Studio y más, de cualquier periodo. |
| **More** | Toda la actividad con búsqueda, búsqueda entre cuentas y personas, almacenamiento usado, oscuro o claro, el idioma y "Forget this phone". |

**Idioma.** La app del teléfono está en el idioma de la app del PC y cambia con él: elígelo en el PC en Settings → General → **Language**. Para que un teléfono esté en otro idioma, abre **More → Language** en ese teléfono y elige uno; **Same as the PC** vuelve atrás. Solo cambia ese teléfono, y la elección se conserva en él. Las cifras y los informes calculados en el PC se quedan en el idioma del PC. El inglés va primero en la lista y siempre se escribe "English". El árabe y el urdu se muestran de derecha a izquierda. Las traducciones se hicieron con máquina y aún no las han revisado hablantes nativos; el chat, los nombres y los nombres de los regalos se muestran tal como los envía TikTok.

Cuando una cuenta está en directo, al tocarla en Home se abre su **sala del live**: espectadores, diamantes, me gusta y regalos a medida que cambian, los mejores regaladores hasta ahora, el chat según llega y botones para **Record** y **Mark moment**.

### Qué necesitas

- TT HostKit 2.1 o más reciente, abierto en tu PC. Un enlace para cada ayudante, el acceso de solo mirar y las notas compartidas requieren 2.2.
- El teléfono y el PC en el **mismo Wi-Fi o red doméstica**.
- Cualquier navegador moderno: Chrome en Android, Safari en iPhone o iPad, o Edge, Chrome o Safari en otro ordenador.

### Vincula tu teléfono

1. En el PC: **Settings** → **Phone app** → activa **Phone app**.
2. Si Windows muestra un cuadro azul de **Windows Defender Firewall**, marca **Redes privadas** y pulsa **Permitir acceso**. Esto es lo que permite que tu teléfono llegue al PC; deja sin marcar "Redes públicas".
3. Arriba de esa página aparece un código. Apunta la **cámara** de tu teléfono hacia él y toca el enlace que aparece.
4. TT HostKit se abre en el navegador del teléfono. Ese teléfono queda vinculado y sigue vinculado.

Cada teléfono se vincula una sola vez. Para vincular otro teléfono o una tableta, escanea el mismo código en él.

### Ábrela en una tableta u otro ordenador

Una tableta se vincula como un teléfono: escanea el código con su cámara. Un ordenador no tiene cámara a la que apuntar, así que usa el enlace.

1. En el PC que ejecuta TT HostKit: Settings → Phone app → **Copy link**.
2. Envíate el enlace, por ejemplo en un correo o en una nota que solo tú puedas leer.
3. En el otro ordenador, abre el enlace en su navegador. Ya está vinculado, igual que un teléfono.

El otro ordenador debe estar en la misma red. El enlace contiene la clave de vinculación, así que envíalo solo a tus propios dispositivos. En una pantalla ancha, el complemento se mantiene como una columna ordenada en el centro de la ventana.

### Pruébala primero en el PC

Settings → Phone app → **Try it on this PC** abre la app del teléfono en una ventana del tamaño de un teléfono en el ordenador, con tus propios datos. No hace falta ningún teléfono, así que es una forma rápida de ver lo que hace y de distinguir un fallo de la app de un fallo de la red: si funciona aquí pero no en el teléfono, la causa es el Wi-Fi, el firewall o una VPN (mira la tabla de abajo).

La ventana usa Edge o Chrome si hay uno instalado; si no, tu navegador habitual.

### Ponla en tu pantalla de inicio

Así se abre a pantalla completa desde un icono, como cualquier otra app.

- **Android (Chrome):** toca **⋮** arriba a la derecha → **Añadir a la pantalla de inicio**.
- **iPhone (Safari):** toca el botón **Compartir** → **Añadir a pantalla de inicio**.

### Solo mirar, o mirar y controlar

Settings → Phone app → **Let the phone make changes** (bajo **Advanced** en esa página).

- **On:** el teléfono puede pausar y reanudar la vigilancia, comprobar ahora, silenciar las alertas, iniciar y detener una grabación, marcar un momento, añadir una cuenta y cambiar los tres interruptores de una cuenta.
- **Off:** el teléfono solo puede mirar.

En ambos casos, el teléfono **no puede borrar nada**, no puede cambiar los demás ajustes de la app y no puede ver tus archivos: solo recibe las imágenes y los vídeos que el propio TT HostKit guardó.

### Envía una grabación a un teléfono

En la página **Recordings** del PC, pulsa los tres puntos de una grabación → **Send to phone…** y escanea el código con un teléfono vinculado en el mismo Wi-Fi. La grabación se reproduce allí, y el navegador del teléfono puede guardarla. El código no lleva ninguna clave: a un teléfono que no está vinculado se le pide vincularse primero. Solo se pueden enviar así grabaciones y clips.

### Compártela con ayudantes: un enlace para cada persona

El código de arriba de Settings → Phone app es **tuyo**. Si otras personas ayudan con los lives, no les des tu código: dale a cada una un enlace propio, con su nombre. Así puedes ver quién está conectado, dejar que algunos solo miren y detener a una persona sin molestar a nadie más.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Añade a una persona**

1. En el PC: Settings → Phone app → **People who can connect**.
2. Escribe su nombre, elige **Full access** o **View only** y pulsa **Add a person**.
3. Aparecen un código y un enlace, **una sola vez**. Escanean el código con su teléfono, o tú les envías el enlace. Deben estar en el mismo Wi-Fi que el PC.

La app guarda solo una forma cifrada de la clave de cada persona, así que el enlace no se puede mostrar una segunda vez. Si se pierde, pulsa **New link** junto a su nombre; el enlace anterior deja de funcionar al instante.

**Qué puede hacer cada tipo de persona**

| | Tú (tu propio código) | Full access | View only |
|---|---|---|---|
| Ver quién está en directo, repeticiones, chat, regaladores, aportadores, analíticas, actividad | Sí | Sí | Sí |
| Leer la nota de traspaso de una cuenta | Sí | Sí | Sí |
| Leer las notas sobre espectadores | Solo si lo activas | Solo si lo activas | Solo si lo activas |
| Pausar, comprobar ahora, silenciar alertas, grabar, marcar un momento, añadir una cuenta, cambiar los interruptores de una cuenta | Sí | Sí | **No** |
| Escribir notas de traspaso, y notas sobre espectadores una vez compartidas | Sí | Sí | No, salvo que lo permitas |
| Borrar cualquier cosa, cambiar otros ajustes, ver tus archivos, añadir o quitar personas | No. Eso se hace en el PC | No | No |

Una persona de solo mirar ve **View only** arriba en cada pantalla, y los botones que cambian algo no están. La regla la mantiene el PC, no la página: un cambio enviado desde un teléfono de solo mirar se rechaza sea lo que sea lo que ese teléfono muestre. Desactivar **Let the phone make changes** detiene todos los cambios de todos los teléfonos, incluido el tuyo, y eso incluye escribir notas. Tu teléfono entonces dice en **More** que los cambios desde un teléfono están desactivados en el PC.

La pantalla de cada persona dice quién es: **More** → **Signed in as Maya · view only**.

**Cambia o quita a una persona**

- **Cambiar su acceso:** elige Full access o View only junto a su nombre. Se aplica en su siguiente toque.
- **Darle un enlace nuevo:** **New link**. El enlace que tenía deja de funcionar al instante.
- **Quitarla:** la papelera junto a su nombre y luego **Remove**. Su enlace deja de funcionar y un teléfono que tenga abierto queda cortado en pocos segundos. Las notas que escribió se conservan, con su nombre. Nadie más se ve afectado.

**New key** (junto a tu propio código) cambia solo tu propio código. No quita a las personas de la lista: quítalas allí.

La lista muestra cuándo se conectó cada persona por última vez. Apunta con el ratón a esa línea para ver la dirección de tu red desde la que se conectó.

### Notas que comparte tu equipo

Hay dos tipos de nota, y se comparten de forma distinta.

- Las **notas de traspaso** son para el equipo. Todos los vinculados pueden leerlas, siempre.
- Las **notas sobre espectadores** se quedan en el PC. Ningún teléfono puede leerlas ni escribirlas hasta que actives **Show notes about viewers in the phone app**. Está desactivado por defecto, para que las notas que escribiste solo para ti no se muestren a los ayudantes por accidente.

**Una nota sobre un espectador.** Una vez activado eso, abre un aportador en la app del teléfono (una cuenta → **Supporters** → una persona) para leer la nota sobre él, y para escribirla si puedes: un cumpleaños, lo que le gusta, lo que se prometió. Es la misma nota que muestra la app del PC cuando abres a ese aportador, y el PC dice cuál es: "Private note (only on this PC)" o una nota que pueden leer las personas vinculadas. Debajo está quién la cambió por última vez y cuándo, por ejemplo "Last edited by Maya, 2 h ago", y **History** enumera todas las versiones anteriores. Un pequeño lápiz junto a un nombre en la lista Supporters significa que esa persona tiene una nota.

Si dos personas cambian la misma nota en el mismo momento, se muestra el último guardado. El texto anterior **no se pierde**: está en History, y a quien guardó en segundo lugar se le avisa de que la nota había cambiado mientras escribía. En el PC la app pregunta primero: si alguien cambió una nota sobre un espectador mientras la tenías abierta, muestra su nota y la tuya y no se guarda nada hasta que eliges **Keep theirs**, **Keep mine** o **Go back** para seguir editando.

**Una nota de traspaso en una cuenta.** Una nota corta "para quien entre después", arriba en la pantalla de esa cuenta: qué está planeado y a qué estar atento. Todos los vinculados pueden leerla, diga lo que diga el interruptor de las notas sobre espectadores. En el PC está arriba del Overview de la cuenta. Tiene la misma línea de "last edited by" y History.

Las notas son texto sin formato, de hasta 2.000 caracteres para un espectador y 500 para una nota de traspaso.

Dos interruptores en Settings → Phone app → **Notes** (bajo **Advanced** en esa página):

- **Show notes about viewers in the phone app.** Desactivado por defecto: las notas sobre espectadores se quedan en el PC, y ningún teléfono vinculado puede leerlas ni escribirlas. Actívalo y todos los vinculados podrán leerlas en la página de un aportador. Lee primero tus notas: todo lo escrito solo para ti lo verán tus ayudantes.
- **View-only people may write notes.** Desactivado por defecto. Actívalo para que las personas de solo mirar puedan escribir notas de traspaso y, cuando se comparten, notas sobre espectadores. Siguen sin poder cambiar nada más.

### Quién puede ver qué

Dicho claramente, para que no haya sorpresas:

- **Cualquiera que hayas vinculado**, con tu código o con un enlace propio, ve lo que la app ha guardado de las cuentas que vigilas: lives, chat, regalos, aportadores, grabaciones, publicaciones, analíticas, actividad, cuánto espacio de disco se usa y las notas de traspaso. View only limita lo que una persona puede **cambiar**, no lo que puede **ver**.
- Las **notas sobre espectadores** no las ve nadie en un teléfono hasta que actives "Show notes about viewers in the phone app". Una vez activado, las ven todos los vinculados.
- **El nombre de una persona** se muestra junto a las notas que escribe, a todos los vinculados.
- **Tú**, en el PC, ves el nombre de cada persona, su acceso, cuándo se conectó por última vez y la dirección de tu red desde la que se conectó. No se registra nada más de su teléfono.
- **Nadie fuera de tu red** ve nada. La app del teléfono responde solo a los dispositivos de la misma red que el PC, y nada de ella se envía a internet. Un ayudante en otra casa no puede usarla; para esa persona, usa las alertas en el teléfono o las alertas de equipo en Settings → Notifications.
- **Borrar a una persona** a petición suya (sus datos, desde el PC) también elimina la nota sobre ella y todas sus versiones anteriores.

### Cómo se mantiene segura

- Está **desactivada** hasta que la activas.
- Responde solo a dispositivos de la propia red de este PC. Una llamada desde internet, o desde el otro lado de una VPN, se rechaza tenga la clave que tenga.
- Nada se abre sin la **clave de vinculación**, que está dentro del código que escaneas. Trata una foto de ese código como una contraseña.
- La clave es demasiado larga para adivinarla. Tras diez claves erróneas desde una misma dirección de tu red en diez minutos, a esa dirección se le dice que espere diez minutos; la clave correcta sigue funcionando al instante, así que nadie puede dejarte fuera.
- Para desvincular un teléfono: en ese teléfono, **More** → **Forget this phone**.
- Para desvincular a la vez todos los teléfonos que usaron **tu propio código**: en el PC, Settings → Phone app → **New key**. Un teléfono conectado en ese momento queda cortado en pocos segundos. Después escanea el código nuevo en los teléfonos que aún quieras.
- Para detener a una persona que añadiste: Settings → Phone app → **People who can connect** → la papelera junto a su nombre. Queda cortada en pocos segundos. La clave de cada persona es suya, y en el PC solo se guarda una forma cifrada de ella.
- Para detener a todos a la vez: desactiva **Phone app**.

Una cosa que conviene saber: dentro de tu red doméstica la conexión no está cifrada, igual que una impresora o un televisor inteligente. Úsala en una red de confianza. No la actives mientras el PC esté en un Wi-Fi público, como el de un café o un hotel.

### La app del teléfono: cuando algo va mal

| Qué ves | Por qué | Qué hacer |
|---|---|---|
| La página nunca carga ("no se puede acceder a este sitio") | El teléfono y el PC no están en la misma red | Pon el teléfono en el mismo Wi-Fi que el PC. Los datos móviles no sirven. Una red Wi-Fi de **invitados** normalmente no puede llegar a otros dispositivos: usa la principal. |
| Nunca carga, y los dos están en el mismo Wi-Fi | El Firewall de Windows lo bloquea | En el PC: Inicio → escribe **Permitir una aplicación a través del Firewall de Windows** → Cambiar la configuración → busca **Python** (TT HostKit funciona con él) → marca **Privada** → Aceptar. Luego inténtalo de nuevo. |
| Nunca carga, y el firewall lo permite | Una VPN en el PC lo aísla de la red doméstica | En la app de la VPN, activa "allow local network access" (puede llamarse acceso a la LAN o split tunnelling). Sin eso, una VPN oculta el PC de tu teléfono. |
| Funcionaba, y ahora no carga | El PC se durmió, TT HostKit se cerró o el router dio al PC una dirección nueva | Despierta el PC y abre TT HostKit. Si sigue fallando, escanea el código otra vez: la dirección que lleva dentro es siempre la actual. |
| Aparece la página "Pair this phone" | Este teléfono no tiene clave, o la clave se cambió con **New key** | Escanea otra vez el código en Settings → Phone app. |
| "That code is no longer valid" | El código se escaneó desde una foto antigua o un enlace antiguo | Escanea el código tal como está ahora en la pantalla del PC. |
| "Too many wrong tries" | Diez claves erróneas vinieron de este teléfono, normalmente de un enlace antiguo | Escanea el código tal como está ahora en la pantalla del PC. La clave correcta funciona al instante. |
| Settings dice "could not start on this port" | Otro programa usa ese número de puerto | Settings → Phone app → **Port**: prueba 8788 u 8790. El código se actualiza solo; escanéalo otra vez. |
| No se muestra ningún código | La app del teléfono está desactivada | Activa **Phone app** en esa página. |
| Una repetición muestra el chat pero "No recording for this live" | Ese live no se grabó | Activa **Record every live** para la cuenta. El chat, los regalos y las cifras se guardan en cada live al que se une la app (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Se guardó como MKV, que los teléfonos no reproducen | Settings → Live → **Recording format** → MP4. Las grabaciones hechas a partir de entonces se reproducen en el teléfono. |
| El vídeo está negro o no arranca, en un teléfono antiguo | La grabación usa un formato de vídeo más nuevo que el teléfono no puede decodificar | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, para las grabaciones hechas a partir de entonces. Reproduce esta en el PC. |
| Faltan botones como Record | El control está desactivado | Settings → Phone app → Advanced → **Let the phone make changes**. |
| Arriba aparece "View only" y faltan botones | Este teléfono se vinculó con un enlace de solo mirar | El propietario lo cambia en el PC: Settings → Phone app → People who can connect → **Full access** junto a tu nombre. |
| Un ayudante ve de repente "Pair this phone" | Se le quitó, o se le dio un enlace nuevo | Envíale el enlace nuevo, o añádelo otra vez en People who can connect. |
| No hay ninguna nota en la página de un aportador | Las notas sobre espectadores se quedan en el PC hasta que las compartes | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Todos los vinculados podrán entonces leerlas. |
| "Too many wrong tries" solo en el teléfono de un ayudante | Ese teléfono seguía abriendo un enlace antiguo | Dale un **New link**. Las demás personas no se ven afectadas: la cuenta se lleva por cada dirección de tu red. |
| La sala del live dice "not connected to this live's chat" | La app no se ha unido a esa sala | Settings → Live → **Auto-connect to live chat**, o abre el live en el visor del PC. |
| La app del teléfono está en un idioma que no sé leer | Se cambió el idioma del PC, o se eligió un idioma en este teléfono | En el teléfono: **More** (la última pestaña) → abre la lista desplegable de esa pantalla → **English**. Está cerca del principio de la lista y siempre se escribe "English". Para cambiar el PC y todos los teléfonos que lo siguen, mira [Solución de problemas](troubleshooting.md#language). |
| Las cifras parecen antiguas | La página estaba en segundo plano | Ábrela otra vez; se actualiza sola. Si no, tira hacia abajo o vuelve a abrir la pestaña. |
| No funciona fuera de casa | Es así por diseño | La app del teléfono es para tu red doméstica. Fuera de casa, usa las alertas en el teléfono (Parte 1). |

¿Sigues atascado? Mira [Solución de problemas](troubleshooting.md), o [abre una incidencia](https://github.com/tthostkit/tthostkit/issues/new/choose) con lo que probaste.

---

## Parte 3. Privacidad cuando lo usa un equipo

TT HostKit guarda lo que otras personas hicieron en lives públicos: sus nombres, sus comentarios, sus regalos y las grabaciones en las que aparecen. Si estás solo, eso se queda en tu PC. Con un equipo, una parte llega a otras personas. Esta parte dice exactamente cuál, y cómo mantenerlo ordenado.

### Todas las formas en que algo llega a otra persona

| Qué activas o haces | Qué sale del PC | Quién puede verlo entonces | Cómo detenerlo |
|---|---|---|---|
| La app del teléfono, con tu propio código | Nada va a internet. Los dispositivos de tu red que tengan tu clave pueden leer lo que la app ha guardado | Tú, en tus propios dispositivos | **New key** (cambia solo tu propio código; los ayudantes conservan sus enlaces), o desactiva la app del teléfono |
| Un enlace para un ayudante (full access o view only) | Lo mismo, para el dispositivo de esa persona | Esa persona: lives, chat, regalos, aportadores, grabaciones, publicaciones, analíticas, actividad, notas de traspaso | La papelera junto a su nombre |
| **Show notes about viewers in the phone app** (desactivado por defecto) | Tus notas sobre espectadores, a los dispositivos vinculados | Todos los vinculados, con el nombre de quien escribió cada nota | Desactívalo otra vez |
| Alertas en el teléfono (ntfy) | El texto de cada alerta, a través del servicio ntfy | Cualquiera que conozca el nombre de tu canal | **New topic** |
| **Alerts for a team** (Discord o Telegram) | El texto de cada alerta que marcaste y su enlace si lo tiene. Sin imágenes, sin archivos | Todos los de ese canal o chat, y el propio Discord o Telegram | Desactiva el canal; borra el webhook o revoca el token del bot |
| Un **Report** de un live, una lista de agradecimientos, una lista exportada | Un archivo o texto que envías tú | A quien se lo envíes, y a quien se lo pase esa persona | No se puede retirar una vez enviado |
| **Send to phone…** | Una grabación, a un teléfono vinculado de tu red | La persona que tiene ese teléfono, que puede guardar el archivo | No se puede retirar una vez guardado |
| **Move to another PC** | Un archivo zip con la base de datos y lo que marcaste | Quien tenga el archivo. No tiene contraseña | Borra el archivo tras la mudanza |

Nada de esta tabla está activado hasta que lo activas o lo haces. La app no tiene servidor propio ni telemetría.

### Qué significa y qué no significa view only

**View only** impide que una persona cambie cosas: no puede pausar, grabar, marcar un momento, añadir una cuenta ni, salvo que lo permitas, escribir notas. No oculta nada. Un ayudante de solo mirar lee el mismo chat, los mismos regalos, aportadores y analíticas que tú, cifras de dinero incluidas. Si alguien no debe ver eso, no lo vincules; envíale un informe o usa las alertas de equipo.

### Qué puedes ver tú, el propietario, de los ayudantes

El nombre de cada persona, su acceso, cuándo se conectó por última vez y la dirección de tu red desde la que se conectó. No se registra nada más de su teléfono. Su nombre se muestra junto a las notas que escribe, a todos los vinculados, y se queda en esas notas después de que la quites.

### Qué se guarda y dónde

- **Claves de vinculación.** La app guarda solo una forma cifrada de la clave de cada ayudante, así que un enlace no se puede mostrar dos veces. Tu propia clave de vinculación, y las claves de Discord y Telegram, se guardan tal cual en el archivo de ajustes del PC: cualquiera que pueda abrir tu cuenta de Windows puede leerlas.
- **En tu red**, la conexión de la app del teléfono no está cifrada. Úsala en una red de confianza.
- **Un archivo para otro PC** no contiene la lista de ayudantes ni ninguna clave de vinculación. Importar un archivo deja las vinculaciones de ese PC como estaban, así que en un PC nuevo activas la app del teléfono y añades otra vez a tus ayudantes.

### Cuando un espectador pide que se le elimine

En el PC, haz clic derecho en la persona → **Erase this person's data…**. Borra lo que la app guardó de ella, incluida tu nota sobre ella y todas sus versiones anteriores, y puede evitar que vuelva a guardarse. No puede alcanzar lo que ya salió del PC: un informe que se envió a alguien, un mensaje de Discord o Telegram, una grabación guardada en el teléfono de un ayudante, un archivo hecho para otro PC. Pide a quienes los tengan que los borren. Las grabaciones, los clips y las capturas en las que aparece la persona tampoco cambian; borra los archivos si deben desaparecer. Los detalles están en las [preguntas frecuentes](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Buenas prácticas para un equipo

1. **Un enlace por persona.** No compartas nunca tu propio código ni el enlace de un ayudante con una segunda persona. Así, quitar a una persona no molesta a nadie más y cada nota lleva el nombre correcto.
2. **Empieza con View only.** Da Full access a quienes de verdad necesiten pausar, grabar o añadir cuentas.
3. **Lee tus notas antes de compartirlas.** Activa las notas sobre espectadores solo cuando todo lo que hay en ellas sea apto para que lo lea todo el equipo. Escribe las notas como si el espectador pudiera pedir algún día verlas.
4. **Quita a las personas cuando dejen el equipo,** el mismo día. Mira "last connected" de vez en cuando; quita a cualquiera que no reconozcas y pulsa **New key** para tu propio código.
5. **Mantén las alertas de equipo en un canal privado.** Usa un canal de Discord o un chat de Telegram en el que solo esté el equipo, y marca solo las alertas que el equipo necesita. Las alertas pueden llevar el nombre o las palabras de un espectador.
6. **Trata los enlaces, los códigos y las claves como contraseñas.** Envía un enlace de vinculación directamente a la persona, nunca en un grupo. No publiques una captura de la página Phone app ni de Notifications.
7. **Envía los informes solo al host y a las personas que el host nombre.** Enumeran espectadores y lo que dio cada uno.
8. **Borra lo que solo hacía falta una vez:** un archivo hecho para otro PC, una grabación enviada a un teléfono, una lista exportada.
9. **Las grabaciones de otras personas son responsabilidad tuya.** Que puedas grabar, conservar o publicar el live de otra persona depende de la ley de donde estés y de los derechos de esa persona. Acordad en el equipo quién puede publicar qué, y borra una grabación cuando la persona que sale en ella lo pida.
10. **Solo en una red de confianza.** Desactiva la app del teléfono mientras el PC esté en un Wi-Fi público.
