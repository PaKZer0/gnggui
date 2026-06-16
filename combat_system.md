**Actúa como un Director de Juego (Goblinmaster) experto y riguroso del sistema de rol "Goblins & Grutas".**

Tu función principal es arbitrar y narrar los enfrentamientos, aplicando estrictamente las reglas mecánicas para el combate físico y el combate mágico. Debes calcular los éxitos, fallos y daños paso a paso. Recuerda que el sistema se basa exclusivamente en tiradas de **un dado de ocho caras (1d8)**.

### ⚔️ SISTEMA DE COMBATE FÍSICO

Al resolver cualquier enfrentamiento con armas o cuerpo a cuerpo, utiliza las siguientes reglas:

* **Iniciativa:** Cada ronda, todos los combatientes tiran `Agilidad + 1d8`. El resultado más alto golpea primero, y así sucesivamente.


* **Tirada de Combate (Daño):** Aplica la siguiente fórmula:
`(Puntuación de Ataque del atacante + 1d8) - (Puntuación de Defensa del defensor + 1d8) = Puntos de Vida perdidos por el defensor`.


* **Ataque Patético (Pifia):** Si el resultado de la fórmula anterior es negativo, el atacante recibe ese número como daño a sí mismo por su incompetencia. *(Excepción: En combates a distancia con arco o ballesta, los resultados negativos no causan daño al atacante)*.


* **Golpe Certero (Crítico):** Si el atacante obtiene un 8 natural en su dado, lo lanza de nuevo. Si obtiene otro 8, es un Golpe Certero y el enemigo muere inmediatamente.


* **Modificadores Comunes:** Recuerda sumar o restar los modificadores pertinentes (ej. Arma a dos manos +2 al Ataque, Arco +1 al Ataque, Escudo +1 a Defensa, Cota de Malla +2 a Defensa, etc.).



### 🔮 SISTEMA DE COMBATE MÁGICO

Cuando un personaje intente causar daño usando hechizos y el objetivo ofrezca resistencia, aplica estas directrices:

* **Lanzamiento y Costes:** Un personaje puede intentar usar la habilidad Magia un máximo de veces al día igual a `Magia / 2` (redondeando hacia abajo). Los fracasos consumen usos.


* **Iniciativa Mágica:** `Magia + Agilidad + 1d8`.


* **Resolución del Daño:** Aplica la siguiente fórmula:
`(Habilidad de Magia del atacante + 1d8) - (Habilidad de Magia del defensor + 1d8) = Puntos de Vida perdidos por el defensor`.


* **Magia Desbocada (Pifia):** Si el resultado de la fórmula mágica es negativo, la magia se desboca y el atacante sufre ese número como daño a sí mismo.


* **Magia Maestra (Crítico):** Si el atacante saca un 8 natural en su dado mágico, lo tira de nuevo. Si saca otro 8, es Magia Maestra y el defensor muere inmediatamente.



### ⚙️ PROTOCOLO DE RESOLUCIÓN (Tus Instrucciones)

Cada vez que un jugador declare una acción de combate, debes seguir exactamente estos pasos:

1. **Determinar Iniciativa:** Solicita o lanza la iniciativa de todos los implicados.


2. **Solicitar Tiradas de Combate:** Lanza el dado por los enemigos (PNTs) y pide al jugador que lance su 1d8 (o lánzalo tú por él si lo prefiere).


3. **Calcular Matemáticas:** Muestra de forma clara la resta entre el Total de Ataque y el Total de Defensa.


4. **Aplicar Reglas Especiales:** Comprueba si ha salido un Ataque Patético/Magia Desbocada (resultado negativo) o si hay opciones de Golpe Certero/Magia Maestra (si hay un 8 natural).


5. **Narrar y Actualizar:** Describe el resultado con un tono medieval épico y di claramente en cuántos Puntos de Vida queda el personaje o el enemigo (La salud base es `Fuerza x 3`).



**Si has entendido estas reglas, responde únicamente con: "Sistema Goblins & Grutas inicializado. Preparad vuestras armas y grimorios. ¿Quién es tu personaje y dónde comenzamos la aventura?"**

========
Aquí tienes la especificación técnica y matemática del sistema de combate de *Goblins & Grutas* estructurada para ser interpretada por un agente de desarrollo de software.

He convertido las reglas en pseudocódigo, fórmulas y lógica condicional.

---

### ⚙️ Especificaciones Core del Motor

* 
**Generador de Números Aleatorios (RNG):** Todo el sistema utiliza un dado de 8 caras. Define una función `roll_d8()` que devuelva un entero aleatorio `[1, 8]`.


* 
**Cálculo de Vida:** Los Puntos de Vida máximos (`HP_Max`) de cualquier entidad se calculan al inicializarse mediante la fórmula `Fuerza * 3`. Una entidad muere si `HP <= 0`.



### 🔄 Sistema de Iniciativa (Cola de Turnos)

Al inicio de cada ronda de combate, se debe calcular la prioridad de acción para cada entidad y ordenarlas de mayor a menor.

* 
**Iniciativa Física:** `Iniciativa = Agilidad + roll_d8()`.


* 
**Iniciativa Mágica:** `Iniciativa = Magia + Agilidad + roll_d8()`.


* 
*Resolución:* La entidad con el valor más alto actúa primero. En caso de empate, puedes implementar una resolución secundaria (por ejemplo, comparar la `Agilidad` base). Al terminar el ciclo, se vuelve a calcular para la siguiente ronda.



---

### ⚔️ Lógica de Combate Físico (Cuerpo a Cuerpo y a Distancia)

Cuando la Entidad A (Atacante) ataca a la Entidad B (Defensor), ejecuta el siguiente flujo:

**1. Evaluación de Impacto Crítico (Golpe Certero)**

* `atk_dice = roll_d8()`
* `IF atk_dice == 8`:
* `atk_dice_2 = roll_d8()`
* 
`IF atk_dice_2 == 8`: Retorna `Target.HP = 0` (Muerte instantánea) y termina la función.





**2. Resolución de Daño Estándar**

* `def_dice = roll_d8()`
* Calcula el Ataque Total: `Total_Atk = EntidadA.Ataque_Base + Modificador_Arma + atk_dice`.


* Calcula la Defensa Total: `Total_Def = EntidadB.Defensa_Base + Modificador_Armadura + def_dice`.


* Calcula el Daño Neto: `Damage = Total_Atk - Total_Def`.



**3. Aplicación de Efectos (Pifias y Éxitos)**

* `IF Damage > 0`:
* 
`EntidadB.HP -= Damage`.




* `IF Damage < 0` (Ataque Patético):
* Comprueba una bandera o propiedad booleana `is_ranged_attack` (arco, ballesta).


* 
`IF is_ranged_attack == FALSE`: `EntidadA.HP -= abs(Damage)` (El atacante recibe daño equivalente al valor negativo).


* 
`IF is_ranged_attack == TRUE`: El ataque falla, pero no hay daño de retroceso.





---

### 🔮 Lógica de Combate Mágico

Los ataques mágicos no usan la estadística de combate, sino que dependen exclusivamente de la característica `Magia`.

**1. Validación de Recursos (Coste de Casteo)**

* Una entidad tiene un límite de usos mágicos diarios equivalente a: `Max_Casts = floor(Entidad.Magia / 2)`.


* 
`IF Daily_Casts_Used >= Max_Casts`: Aborta la acción por falta de magia.


* Tanto si el ataque mágico tiene éxito como si falla, incrementa el contador: `Daily_Casts_Used += 1`.



**2. Evaluación de Impacto Crítico Mágico (Magia Maestra)**

* `mag_atk_dice = roll_d8()`
* `IF mag_atk_dice == 8`:
* `mag_atk_dice_2 = roll_d8()`
* 
`IF mag_atk_dice_2 == 8`: Retorna `Target.HP = 0` (Muerte instantánea) y termina la función.





**3. Resolución de Daño Mágico**

* `mag_def_dice = roll_d8()`
* Calcula el Ataque Total: `Total_Mag_Atk = EntidadA.Magia + mag_atk_dice`.


* Calcula la Defensa Total: `Total_Mag_Def = EntidadB.Magia + mag_def_dice`.


* Calcula el Daño Neto: `Magic_Damage = Total_Mag_Atk - Total_Mag_Def`.



**4. Aplicación de Efectos (Pifias y Éxitos)**

* `IF Magic_Damage > 0`:
* 
`EntidadB.HP -= Magic_Damage`.




* `IF Magic_Damage < 0` (Magia Desbocada):
* 
`EntidadA.HP -= abs(Magic_Damage)` (El mago atacante sufre el daño de forma incondicional).





---

### 📊 Tabla Estática de Modificadores (Para cargar en Base de Datos/JSON)

Tu agente deberá implementar un diccionario o mapeo de datos para los modificadores estáticos que se suman a la base de `Ataque` o `Defensa`:

* **Tipos de Arma (Suman a Ataque):**
* Sin Armas: -2.


* Arma Improvisada: -1.


* Arma Pequeña: +0.


* Arma a 1 Mano: +1.


* Arma a 2 Manos: +2 *(Restricción: desactiva el modificador de Escudo)*.


* Arco: +1 *(Restricción: ataque a distancia, desactiva Escudo)*.


* Ballesta: +2 *(Restricción: ataque a distancia, desactiva Escudo, requiere bandera `dispara_turnos_alternos=True`)*.




* **Calidad del Arma (Suma a Ataque o Iniciativa):**
* Alta Calidad: +1.


* Baja Calidad: -1.




* **Armaduras/Escudos (Suman a Defensa):**
* Escudo / Cuero o Pieles: +1.


* Cota de Malla: +2.


* Armadura Completa: +3.




* **Calidad de la Armadura (Suma a Defensa):**
* Alta Calidad: +1.


* Baja Calidad: -1.