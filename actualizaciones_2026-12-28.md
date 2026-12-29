# Actualizaciones 2026-12-28

### [2026-12-28 15:55] Empieza: 1000+ platillos, favoritos y un generador que no repite
**Lo que pidió el usuario:**
1. Mucha más variedad de menús: mínimo 1000 en total. Se vale repetir platillos con variaciones. Nada rebuscado: cosas reales, de diario y con presupuesto moderado.
2. Poder elegir favoritos para repetir, y que el algoritmo ponga esos mismos o parecidos.

**Diagnóstico (12 semanas simuladas):** el problema no era solo cuántas recetas hay. De 339, solo salían 19 desayunos, 18 comidas, 26 cenas y 11 colaciones distintas; el 62 % de los desayunos se repetía de una semana a la siguiente. El generador siempre escoge las más baratas y no recuerda lo que ya puso. Con 1000 recetas y el mismo generador se vería casi igual.

**Plan:** recetario por componentes (guiso, proteína, guarnición) escrito a mano, memoria de semanas pasadas, favoritos ❤️ con parecidos, y un recetario en la app para buscarlos y marcarlos.

### [2026-12-28 16:20] Precios reales y locales (se investigó, no se inventó)
- **Profeco, Quién es Quién en los Precios:** 10,848 precios observados en la CDMX del 17 al 23 de diciembre (Walmart, Bodega Aurrera, Neto, mercados públicos y 59 tortillerías).
- **Central de Abasto (SNIIM), 28 de diciembre:** mayoreo de frutas y verduras.
- **Hallazgo:** el estimado de antes (mayoreo + 30 %) se quedaba corto. Comparando 36 productos que aparecen en las dos fuentes, en el mercado cuestan **1.9 veces** el mayoreo (mediana). Se corrigió: ahora manda el precio visto en el mercado y el factor solo se usa donde Profeco no revisa.
- El jitomate anda en $69-80/kg: por eso hay más platillos en salsa verde ($30/kg el tomate verde).
- 14 alimentos nuevos (col, acelga, chícharo, betabel, plátano macho, masa, chorizo, mayonesa, guajillo, pasilla, chipotle, maíz pozolero, hígado).
- Dos tiendas se agrupan porque cobran casi lo mismo o venden lo mismo: "Walmart o Bodega Aurrera" y "Tiendas 3B o Neto".

### [2026-12-28 16:45] Recetario: de 339 a 1,438
- 292 desayunos, 606 comidas, 367 cenas (1,265 platillos) y 173 colaciones. Escritos por familias: se eligió a mano qué combinaciones existen de verdad (nada al azar) y cada una trae gramos, pasos y un consejo de cocina o nutrición.
- Revisión automática: kcal, proteína y costo por porción dentro de rango; ningún nombre repetido; dos variaciones del mismo platillo siempre cambian al menos un ingrediente.
- `platillos.py` reconoce a qué platillo pertenece cada receta (tacos, crema, guiso en salsa verde...) para rotarlos y para encontrar parecidos.

### [2026-12-28 17:00] Generador: memoria, favoritos y lo que de verdad gastas
- **Memoria de 8 semanas:** lo que ya comiste no vuelve a salir en 4 a 8 semanas. Antes, el 62 % de los desayunos se repetía de una semana a otra; ahora, 0.
- **No repite el platillo en la semana** aunque cambie un ingrediente.
- **Favoritos ❤️:** esos sí se repiten (hasta 3 desayunos, 2 comidas, 3 cenas y 3 colaciones por semana) y lo que se les parece sale más, diciendo a cuál se parece.
- **Temporada:** en enero no propone mango ni sandía; sí mandarina y guayaba.
- **Presupuesto sobre lo que gastas de verdad** (paquetes enteros menos lo que te sobra en la despensa), con los precios de tus tiendas. Al comparar recetas también cuenta lo que se echaría a perder.
- **Cuando no cabe en tu tope**, cambia comidas por otras de sus opciones, buscando la que aprovecha lo que ya se compró. 48 semanas simuladas con tope de $600: todas caben, con 25 platillos distintos por semana (en una fueron 18).
- **Despensa:** lo que te queda de una semana (arroz, frijol, aceite, papa, queso) ya viene palomeado en la lista de la siguiente, y el menú prefiere recetas que lo usan. En la caja: la primera semana cuesta más ($830 a $885 en la simulación) porque se compra la despensa; desde la quinta promedia ~$625.
- "Cambiar" ofrece 6 opciones por comida (eran 3 o 4), surtidas y distintas cada día.
- Pruebas: 6 suites actualizadas; el barrido de 156 perfiles pasó sin menús imposibles y ahora corre en 3 procesos (74 s).

### [2026-12-28 17:20] App, dashboard y API
- **App Nutri:** botón ❤️ en cada comida; "Cambiar" ahora abre la lista de opciones con precio (antes había que darle vueltas una por una); **📖 Recetario** con buscador, filtros, pasos y consejo; dice de qué favorito es parecida una comida y cuánto de lo que pagas es despensa.
- **API:** `guardar_favorito.php` y `get_favoritos.php`. Un ❤️ quita el 👎 y al revés. Probada con una base temporal (7 de 7).
- **Dashboard:** campo "❤️ Mis favoritas", precios de tus tiendas y ahora muestra el mismo menú que la app (antes podía generar otro).
- **Demo:** ya no puede ver tus ❤️ ni tus 👎 (antes, los 👎 guardados en la laptop podían colarse).
- **Arreglos de paso:** 14 recetas viejas pedían chile jalapeño en la lista cuando los pasos decían guajillo o chipotle; el pozole pedía elote en lugar de maíz pozolero.
- **Revisión de cocina:** la verdura que se cuece rápido ahora entra al final (antes los pasos decían 25 minutos para el nopal junto con el pollo) y lo asado se guarda crudo y sin limón para el día siguiente.

### [2026-12-28 17:45] Primer intento de publicar: GitHub lo detuvo (y tenía razón)
- Las pruebas de allá fallaron en una: el ejemplo de la demo salía distinto que en la laptop. **No se publicó nada.**
- Causa: no era el menú. Al armar el entreno del atleta virtual, el motor leía por dentro la configuración real de la laptop. Era un error de antes: la demo pública podía cambiar según la configuración de la laptop.
- Arreglo: la demo ve solo su propia configuración, con una prueba que falla si alguien vuelve a leer la real. Comprobado en una copia limpia, como la que usa GitHub: sale idéntica.

### [2026-12-28 18:03] Publicado y revisado en vivo
- GitHub: 6 suites de Python, 7 de la app y 2 de PHP en verde; Nutri publicada.
- **En vivo a 375 px:** menú con 7 opciones por comida y su precio, recetario con 1,438 platillos (buscar "pozole" da 6), sin desbordes. API: lista de favoritos responde, sin token rechaza (401) y un id malo también (400). No se escribió ningún favorito de prueba.
- **Menú de esta semana:** se rehízo con las **mismas 28 comidas** (el súper ya puede estar comprado); solo cambian las opciones y los precios. Sirve de comparación: 16 de sus 20 platillos ya habían salido en las 4 semanas anteriores. El de la semana siguiente, en el ensayo, trae 0 repetidos.
- Configuración: tiendas y presupuesto guardados en la laptop y en la nube.
- Un favorito fuera de temporada (mango en enero) no sale, pero sí jala algo parecido.

### [2026-12-28 18:17] Últimos detalles antes de cerrar
- **Texto del menú:** "16 de las últimas 4 semanas" se entendía al revés. Ahora dice "16 ya habían salido en las 4 anteriores", en la app y en el dashboard.
- **Recetario al cambiar de red** (de Wi-Fi a datos): el hosting puede contestar con una página de verificación y la app la guardaba como si fuera el recetario. Ya no la guarda, y "Reintentar" recarga la app si hace falta. Mismo arreglo en GymTracker.
- **Pruebas más rápidas:** las dos suites largas se reparten en 4 procesos, con la misma salida línea por línea (barrido de 327 a 131 s, simulación de 282 a 151 s). Probado con un error a propósito: sí falla.
- El barrido ya revisa 23,040 semanas (la documentación seguía diciendo 19,200).
- **Ensayo de la semana del 4 de enero con el servidor real, sin guardar nada:** 25 platillos distintos, 0 repetidos de las 5 semanas anteriores, dentro del tope y sin avisos.

### [2026-12-28 18:40] Lo que sobra, con ojo de cocina
- **Un riesgo en la lista:** decía "te sobran 206 g de pechuga para otras semanas" sin avisar que hay que congelarla, y a la semana siguiente la daba por buena. Cruda dura 1 o 2 días en el refri. Igual con las claras, el pan de caja o una lata de sardina abierta.
- Ahora la lista dice "al congelador en porciones", y la semana siguiente "te quedan ≈ 200 g, en el congelador". También hay una nota para la carne cruda: lo que no uses en 2 días, al congelador.
- La leche y el yogur abiertos solo cuentan para la semana siguiente (antes, 2 meses).
- **Con esas cuentas el gasto subió un poco** y al medir 4 meses seguidos salió otro detalle: cuando se llena la memoria de 8 semanas, los platillos baratos se acaban y 3 de 48 semanas no cabían en $600. Arreglo: primero puede volver algo de hace un mes; repetir dentro de la semana es lo último.
- **Resultado en 48 semanas simuladas:** caben las 48, con 25 platillos distintos por semana (en una fueron 18), 0 de la semana anterior y más de 200 distintos en 4 meses (el generador de antes servía 74 en 3 meses).
- **Topes de la semana:** la sardina podía salir 3 veces aunque su tope es 2, porque las sobras se contaban un día tarde. Ahora un guiso para dos días cuenta dos desde que se cocina.
- Pruebas nuevas: la lista que rehace el teléfono es igual a la del motor, producto por producto; los topes con sobras; y que lo que vuelve por presupuesto no sea de las últimas 2 semanas.

### [2026-12-28 19:04] Claras de huevo fresco
- **Claras:** iba a poner "congélalas", pero el USDA dice que un envase abierto dura 3 días y no se congela. Lo real en casa es apartarlas: la receta dice "2 claras" y la lista pide huevo fresco para eso. El envase solo sale si son muchas.
- La lista ya no dice "congélalo" de lo que no se congela (lechuga, pepino, jícama, papa).
- **Dieta baja en carbos:** probé un arreglo para que siempre llegue a su regla. Con un perfil daba 8 de 8 semanas, pero al medir otros, con uno de 90 kg no salía menú. Lo quité. Queda como estaba: avisa los días que no pudo.

### [2026-12-28 19:30] Publicado y revisado otra vez
- GitHub en verde (las pruebas ahora tardan ~5 minutos, antes ~8) y Nutri al día, vista a 375 px.
- **Menú de esta semana** otra vez con las mismas 28 comidas: ahora con la lista que dice qué congelar. Al pasar a claras enteras una cena iba a cambiar por 1 g de proteína; al rehacer una semana ya comprada se permite 2 % menos en un día.

### [2026-12-28 20:32] Menú de esta semana rehecho de martes a domingo
- El lunes se dejó como estaba (ya era de noche) y no cuenta en la lista del súper. De martes a domingo: 22 platillos nuevos, ninguno de las 4 semanas anteriores, sin avisos y dentro del tope.
- El martes no trae "sobras del lunes": se cocina ese día. Cuando cabe, el platillo de antes quedó como opción en "Cambiar" (15 de 24 comidas).
- Revisado antes y después de subirlo: kcal, proteína, topes de la semana y la misma lista en el teléfono y en el motor (33 renglones). El menú anterior quedó respaldado en la laptop.
- Se hizo con una copia del generador, sin cambiar el del repositorio: el botón "Generar otro menú" del dashboard todavía rehace la semana entera, también los días que ya pasaron.

### Pendiente
- Ver la primera semana completa con el generador nuevo (se arma sola el domingo en la noche).
- Decidir si "Generar otro menú" debe respetar los días que ya pasaron.
- Los precios son de diciembre de 2026: conviene volver a consultarlos cada 2 o 3 meses.
