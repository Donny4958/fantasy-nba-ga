---
tags: [proyecto, entregable, explicacion]
estado: borrador
version_tecnica: "[[Ficha ICC390]]"
---
# Ficha ICC390, explicada en términos simples

Esta nota dice **lo mismo** que la [[Ficha ICC390]], pero con palabras sencillas, ejemplos y sin dar nada por sabido. Si algo choca entre las dos, manda la ficha original.

**Integrantes:** Paul Cruz Gomez, Luis Andres Mendivil Aguilera
**Basado en:** [[Parshall 2025]], un artículo que usó un algoritmo genético para proponer intercambios en fantasy de fútbol americano (NFL). Nosotros lo pasamos a basketball (NBA).

---

## Antes de empezar: ¿qué es Fantasy NBA?

- Un grupo de personas (aquí **12**) forma cada una un **equipo imaginario** con jugadores reales de la NBA. A ese equipo se le llama **roster**, y cada uno tiene **13 jugadores**.
- Cada vez que un jugador real juega un partido, sus estadísticas (puntos, rebotes, asistencias…) se convierten en **puntos de fantasy** para el equipo que lo tiene.
- Cada semana juegas **contra otro equipo de la liga**, y gana quien sume más puntos. A eso se le llama **H2H** (*head to head*, "cara a cara").
- Al final de la temporada están los **playoffs de fantasy**: las últimas semanas, donde se decide quién es campeón. Es lo que más importa ganar.
- Los equipos pueden **intercambiar jugadores** entre ellos. Si los dos están de acuerdo, el cambio se hace.

**Nuestro problema** trata de esos intercambios: ¿qué cambios le conviene proponer a mi equipo?

---

## 1. El problema

**En una frase:** decidir qué intercambios proponer (hasta 3) para que mi equipo sume más puntos, sobre todo en los playoffs, y que cada rival crea que también le conviene.

**Más despacio:**
- No buscamos un solo cambio, sino un **paquete de hasta 3 cambios**, cada uno con un rival.
- En cada cambio puedo dar **de 1 a 3 jugadores** y recibir **de 1 a 3 jugadores**.
- Tenemos dos metas al mismo tiempo:
  1. **Que yo gane de verdad**, sobre todo en los playoffs.
  2. **Que el rival diga que sí.** Si el trato no le parece bueno, lo rechaza y no sirve de nada.

Las dos metas chocan: entre más me conviene a mí, menos le conviene al otro. El chiste es encontrar el mejor equilibrio.

---

## 2. Entrada: los datos del problema

Son los datos que hay que tener antes de poder buscar una respuesta. Si cambian los datos, cambia el problema.

### Sobre la liga
- **12 equipos** de **13 jugadores** cada uno. Uno de ellos es el mío.
- **Lugares en la alineación (slots):** cada día solo **10** de mis 13 jugadores suman puntos. Los otros 3 se quedan en la banca. Los 10 lugares son:
  - **PG** (base), **SG** (escolta), **SF** (alero), **PF** (ala-pívot), **C** y **C** (dos pívots).
  - **G**: cualquier base o escolta.
  - **F**: cualquier alero o ala-pívot.
  - **UTIL** y **UTIL**: cualquier jugador.
- Un jugador puede servir para varias posiciones. Por ejemplo, alguien que es PG y SG cabe en PG, en SG, en G o en UTIL.

### Cómo se cuentan los puntos
Usamos el sistema de ESPN, el mismo que usó el artículo:

| Lo que hace el jugador | Puntos de fantasy |
|---|---|
| Cada punto anotado | +1 |
| Cada triple | +1 extra |
| Cada tiro de campo que entra | +2 |
| Cada tiro de campo que intenta | −1 |
| Cada tiro libre que entra | +1 |
| Cada tiro libre que intenta | −1 |
| Cada rebote | +1 |
| Cada asistencia | +2 |
| Cada robo | +4 |
| Cada tapón | +4 |
| Cada pérdida de balón | −2 |

Ejemplo: un jugador mete 20 puntos (8 de 15 tiros, incluidos 2 triples, y 2 de 2 tiros libres), con 5 rebotes, 4 asistencias, 1 robo y 3 pérdidas.
20 + 2 + 16 − 15 + 2 − 2 + 5 + 8 + 4 − 6 = **34 puntos de fantasy**.

### Proyecciones
- Para cada jugador necesitamos una **proyección**: cuántos puntos de fantasy se espera que haga por partido.
- También el **calendario de la NBA**: qué días juega cada equipo. Un jugador que juega 4 partidos en una semana vale más esa semana que uno que juega 2.

### Calendario de la temporada
- Las semanas de fantasy van de **lunes a domingo**.
- Semana 1 = 19 al 25 de octubre de 2026. **Hoy estamos en la semana 3.**
- La última es la **semana 25** (5 al 11 de abril de 2027).
- Los **playoffs** son las semanas **23, 24 y 25** (22 de marzo al 11 de abril).
- Los puntos de playoffs pesan **1.2 veces** (20 % más). Para compensar, las semanas normales pesan **0.97**. Este truco viene del artículo.

### Agentes libres
- Son jugadores que nadie tiene en su equipo. Si un día me falta alguien para un lugar, puedo usar al mejor agente libre disponible.

### Cómo piensa cada rival (sus "sesgos")
Las personas no evalúan un trato como una calculadora. Tenemos datos de lo que el rival **ve** (las estadísticas de los últimos 15 días, la fama del jugador, su lugar en la tabla) y con eso estimamos lo que **cree**. Esto se explica en la sección 5.

---

## 3. Salida: qué forma tiene una respuesta

Una respuesta es una **lista de hasta 3 intercambios**. Cada intercambio dice tres cosas:
1. **Con quién**: qué rival.
2. **Qué doy**: de 1 a 3 jugadores míos.
3. **Qué recibo**: de 1 a 3 jugadores del rival.

**Ejemplo de una respuesta:**
- Trato 1: con el equipo 4, doy a *Jugador X* y recibo a *Jugador Y* y *Jugador Z*.
- Trato 2: con el equipo 9, doy a *Jugador U* y *Jugador V* y recibo a *Jugador Q*.

**Reglas de la respuesta:**
- Un jugador mío no puede ir en dos tratos a la vez, porque no puedo dar al mismo jugador dos veces.
- **Sí** se vale hacer dos tratos con el mismo rival, como dos negociaciones separadas, siempre que sean jugadores distintos.

**Ojo:** la respuesta es la **lista de tratos**. El número "gano 18 puntos" no es la respuesta: es **qué tan buena** es la respuesta. La ficha pide no confundirlos.

---

## 4. Espacio de búsqueda: ¿cuántas respuestas posibles hay?

Es contar **todas las listas de tratos que podrían armarse**, buenas o malas.

### Paso 1: un solo trato
- De mis 13 jugadores puedo dar 1 (13 formas), 2 (78 formas) o 3 (286 formas). En total, **377 formas** de elegir qué doy.
- Lo mismo con lo que recibo: 377 formas.
- Hay **11 rivales** posibles.
- Un solo trato: 11 × 377 × 377 = **1,563,419** posibilidades.

### Paso 2: listas de hasta 3 tratos
Ahora hay que combinar tratos de 1, 2 o 3 a la vez, quitando los que repiten jugadores. El resultado es aproximadamente
**64,000,000,000,000,000** (6.4 × 10¹⁶) posibilidades.

**Para darse una idea:** si una computadora revisara un millón de respuestas por segundo, tardaría unos **2,000 años** en revisarlas todas.

### Instancia pequeña (para hacer a mano o en pizarrón)
- 4 equipos de 8 jugadores, cambios de 1 por 1 y hasta 2 tratos.
- Un trato: 3 rivales × 8 × 8 = 192.
- Pares de tratos compatibles: 15,456.
- Total: **15,648** posibilidades.

---

## 5. Función objetivo: cómo se califica una respuesta

Le ponemos **dos calificaciones** a cada respuesta. Las dos se quieren lo **más alto posible**.

### Antes: ¿cuántos puntos hace un equipo?
Para cada día que falta de temporada:
1. Se ve qué jugadores del equipo **tienen partido** ese día.
2. Se acomodan en los 10 lugares de la alineación **de la mejor forma posible**. Es como un rompecabezas: cada jugador va solo en un lugar donde quepa, y se busca que la suma sea lo más alta posible.
3. Se suman los puntos de ese día.

Se suman todos los días y se obtienen los **puntos esperados del equipo** en lo que queda de temporada. Los de playoffs cuentan 1.2 veces.

**Ganancia de un trato** = puntos de mi equipo **después** del cambio − puntos **antes** del cambio.

### Calificación 1: ¿cuánto gano yo? (f₁)
**Idea:** sumar lo que gano con cada trato y **restar el doble de los riesgos**.

- **Lo que gano:** cada trato se evalúa por separado, como si fuera el único, y se suman.
- **Los riesgos:** los rivales deciden cada uno por su lado. Puede que unos acepten y otros no. Si alguna de esas combinaciones me deja **peor que antes**, eso es un riesgo, y lo que perdería se resta **dos veces**.

**Ejemplo con 3 tratos:**

| Trato | Qué pasa | Gano si se acepta solo |
|---|---|---|
| A | Doy a mi pívot titular y recibo un buen base | +6 (mi pívot suplente cubre) |
| B | Doy a mi pívot suplente y un alero, y recibo un alero estrella | +7 (mi pívot titular cubre) |
| C | Doy un escolta y recibo un pívot | +3 |

Si aceptan **A y B pero rechazan C**, me quedo **sin ningún pívot** y quedo en **−4** respecto a como estaba. Eso es un riesgo.

- Ganancias sumadas: 6 + 7 + 3 = **16**
- Castigo por el riesgo: 2 × 4 = **8**
- **Calificación 1 = 16 − 8 = 8**

**¿Por qué el doble?** Está estudiado que a las personas perder algo les duele más o menos el doble de lo que les alegra ganar lo mismo (la "aversión a la pérdida"). El castigo refleja eso.

### Calificación 2: ¿qué tan atractivo le parece al rival? (f₂)
**Idea:** para cada trato se calcula cuánto **cree** ganar el rival. La calificación es la del trato **menos atractivo**, porque basta con que un rival diga que no para que el paquete falle.

**¿Por qué "cree" y no "gana"?** Las personas tienen sesgos al evaluar. Modelamos 5:

| Sesgo | Qué significa | Ejemplo | Valor supuesto |
|---|---|---|---|
| **Recencia** | Le da demasiado peso a lo que pasó en los últimos días | Un jugador que lleva una buena racha de 2 semanas le parece mejor de lo que es | Mezcla 30 % lo reciente y 70 % la proyección |
| **Urgencia** | Le importa más ganar ya que ganar en marzo | Un equipo que va perdiendo quiere puntos esta semana | Cada semana futura vale 5 % menos para él (15 % si va en los últimos 4 lugares) |
| **Dotación** | Lo que ya es suyo le parece más valioso | Le cuesta soltar a "su" titular aunque le den algo mejor | Valora a sus titulares 30 % más |
| **Cantidad** | No le gustan los tratos desiguales | Recibir 3 jugadores por 1 lo obliga a soltar a otros | Resta 5 puntos por cada jugador de diferencia |
| **Fama** | Se deja llevar por el nombre del jugador | Un jugador famoso le parece más valioso | Peso de 10 % |

Estos valores son **supuestos**: no los medimos con personas reales. Por eso después se prueba qué pasa si se cambian (eso se llama análisis de sensibilidad).

### ¿Por qué dos calificaciones y no una?
Porque chocan: el trato que más me conviene es el que menos le gusta al rival. En lugar de inventar cuánto vale una contra la otra, el algoritmo entrega **varias respuestas que son buenas de distinta forma**:
- Algunas me dan mucho, pero al rival le parecen apenas aceptables (un "robo").
- Otras me dan menos, pero al rival le parecen irresistibles.
- Ninguna es mejor que otra **en las dos cosas a la vez**.

A esa colección de respuestas se le llama **frente de Pareto**. Al final, nosotros elegimos de ahí según el rival.

---

## 6. Restricciones: qué hace inválida una respuesta

Hay reglas que **no se pueden romper** (si se rompen, se corrige la respuesta) y reglas que **se pueden romper con castigo** (la respuesta queda mal calificada).

### Reglas que no se pueden romper (se corrige la respuesta)
1. **Tamaño:** de 1 a 3 tratos, y en cada uno de 1 a 3 jugadores por lado. Si sobra uno, se quita; si falta, se agrega.
2. **Sin repetir jugadores:** no puedo dar al mismo jugador en dos tratos. Si pasa, se quita de uno.
3. **Equipos de 13:** si un equipo recibe más jugadores de los que da, tiene que **soltar a sus peores jugadores** para volver a 13. Esa pérdida **se cuenta** en su ganancia.
4. Al soltar jugadores, no se puede soltar a uno que esté en otro trato de la lista.

### Reglas que se pueden romper con castigo
5. **Cada trato debe darme ganancia.** No tiene sentido incluir un trato que me resta.
6. **Cada rival debe creer que gana.** Si alguno cree que pierde, no va a aceptar.

Una respuesta que rompe las reglas 5 o 6 no se borra. Se queda con mala calificación, y el algoritmo siempre prefiere una que sí las cumpla. A veces una respuesta "casi válida" sirve para llegar a una muy buena.

---

## 7. Línea base: el método más tonto para comparar

Para decir que nuestro algoritmo es bueno hay que compararlo con algo sencillo. Si no le gana a lo sencillo, no sirve.

1. **Al azar:** armar muchas listas de tratos al azar y quedarse con las mejores.
2. **Avaricioso (*greedy*):** revisar todos los cambios de 1 jugador por 1 jugador (son 1,859), ordenarlos de mejor a peor y tomar los 3 mejores que el rival aceptaría.
3. **El algoritmo del artículo:** busca un solo trato y junta las dos metas en un solo número, con pesos elegidos a mano.

**Qué resultado dan:** todavía no se sabe, porque se mide cuando se programe. Se compara qué tan buenas son las respuestas de cada método en las dos calificaciones.

---

## 8. ¿Conviene un algoritmo evolutivo?

**Respuesta corta: sí.**

1. **Hay demasiadas respuestas para revisarlas todas** (unos 2,000 años al ritmo de un millón por segundo).
2. **Calificar cada respuesta es caro.** Hay que acomodar la alineación de cada día que falta de temporada (unos 145 días) para cada combinación de tratos aceptados, y además calcular lo que cree cada rival.
3. **No buscamos una respuesta sino varias** (el frente de Pareto). Los algoritmos evolutivos trabajan con muchas respuestas a la vez, así que encajan bien con eso.
4. **El castigo por riesgo impide atajos.** Sin él, se podrían calificar los tratos sueltos y luego escoger los mejores 3. Con él, hay que evaluar combinaciones, y ese atajo ya no funciona.

### ¿Qué es un algoritmo evolutivo?
Imita la evolución natural:
1. Se arma una **población**: muchas respuestas al azar.
2. Se **califican** todas.
3. Las mejores se **cruzan**: se mezclan dos respuestas buenas para crear una nueva.
4. Se hacen **mutaciones**: cambios pequeños al azar, como cambiar un jugador por otro.
5. Se quedan las mejores y se repite muchas veces.

Con el tiempo, la población se llena de respuestas cada vez mejores. Usaremos uno llamado **NSGA-II**, que está hecho para buscar con dos o más calificaciones a la vez.

---

## Glosario

| Término | Significado |
|---|---|
| **Roster** | Los 13 jugadores de un equipo de fantasy |
| **Slot / lugar titular** | Un lugar de la alineación que sí suma puntos ese día |
| **Banca** | Jugadores del roster que no están en la alineación ese día |
| **H2H** | Formato donde cada semana juegas contra un rival |
| **Playoffs de fantasy** | Las últimas semanas (23–25), donde se decide el campeón |
| **Proyección** | Puntos que se espera que haga un jugador por partido |
| **Agente libre** | Jugador que no está en ningún equipo y se puede tomar |
| **Trato / intercambio** | Yo doy jugadores a un rival y él me da jugadores |
| **Sesgo** | Error típico de las personas al juzgar algo |
| **Frente de Pareto** | Respuestas donde no se puede mejorar una calificación sin empeorar la otra |
| **NSGA-II** | Algoritmo evolutivo para problemas con varias calificaciones |
| **Línea base** | Método sencillo contra el que se compara el nuestro |
| **Análisis de sensibilidad** | Probar qué pasa si cambiamos los valores supuestos |
| **Instancia** | Un caso concreto del problema, con sus datos |

Relacionado: [[Ficha ICC390]] · [[ADR-007 Parámetros de la instancia]] · [[Modelo de sesgos del rival]]
