# Estado real de las peticiones (generado por `scripts/real_status.py`; no editar a mano)

305 peticiones (sin las que no aplican). «HECHO» en el registro es la etiqueta de Claude; aquí cuenta solo lo que se comprueba. «Comprobado en salidas» = existe y es coherente con los datos reales, no que sea correcto; eso es «validado con verdad».

| Nivel | Peticiones |
|---|---|
| 0 sin construir | 17 |
| 1 construido, sin comprobar | 97 |
| 2 comprobación que falla | 127 |
| 3 comprobado en salidas | 64 |
| 4 validado con verdad | 0 |

## Por paquete del plan (en el orden de ejecución)

«¿Cerrado?» lo calcula este programa: sí solo si la prueba principal pasa (todas sus comprobaciones de la auditoría en «ok») y todas las peticiones del paquete están comprobadas en salidas (nivel 3 o 4).

| Paquete | Peticiones | sin construir | construido, sin comprobar | comprobación que falla | comprobado en salidas | validado con verdad | Se cierra con | Prueba principal | ¿Cerrado? |
|---|---|---|---|---|---|---|---|---|---|
| B1 Base · velocidad y uso de la nube | 10 | 0 | 0 | 10 | 0 | 0 | Un partido de 3,5 h desde cero en ≤ 8 h en la nube, a 0 € (dentro de las cuotas gratuitas), sin perder calidad (los mismos golpes que la referencia); CPU, GPU y memoria por etapa medidas en cada ejecución | falla | no |
| B2 Base · robustez (nada se cuelga, todo se recupera) | 5 | 0 | 2 | 3 | 0 | 0 | Prueba por cada caso de error y cuelgue; 0 etapas con error en la referencia | ok | no |
| B3 Base · mejores modelos (estado del arte medido) | 10 | 0 | 0 | 10 | 0 | 0 | Cada candidato medido frente al actual (precisión con datos anotados y fotogramas/s en el PC) | ok | no |
| B4 Base · no perder golpes | 7 | 0 | 0 | 6 | 1 | 0 | Recall F3Set y RacketVision por lado y tipo, sin bajar la precisión | falla | no |
| B5 Base · exportación | 1 | 0 | 0 | 1 | 0 | 0 | Vídeos por golpe en ≤ 20 min sin cuelgues | ok | no |
| B6 Base · referencia definitiva de los 4 partidos | 4 | 0 | 0 | 1 | 3 | 0 | 4 partidos sin errores de etapa; auditoría generada | ok | no |
| B7 Base · aplicación autónoma en la nube | 36 | 0 | 0 | 28 | 8 | 0 | Un partido nuevo de principio a fin sin el chat ni el PC (subir el vídeo, el clic de identidad y aprobar; la cola de la nube hace el resto); capturas de cada pantalla sin fallos | falla | no |
| B8 Base · orquestador único: la cola de la nube | 15 | 0 | 12 | 3 | 0 | 0 | La cola de la nube como única entrada: el chat y la web envían, paran y reanudan trabajos con el mismo código; estado y gasto a la vista (nube-logs) | ok | no |
| N Nube · toda la aplicación en la nube (el usuario solo sube los partidos), 0 € al mes | 19 | 0 | 19 | 0 | 0 | 0 | La nube da lo mismo que el PC en F3Set y en los 6 partidos (N0-N1); un partido nuevo de principio a fin desde la aplicación del PC (subir, clic, aprobar; #301); gasto del mes 0 € con el tope de la cuenta | — | — |
| NN Nube nativa e híbrida · N infraestructuras por adaptadores y descubrimiento; cada pieza con su prueba de concepto | 14 | 0 | 14 | 0 | 0 | 0 | La prueba de 10 min da lo mismo en el PC, Modal, Kaggle y la nube de Claude (CPU) con el mismo código; vídeo, ejecución de modelos y cada modelo decididos con su prueba de concepto medida (docs/nube_nativa.md) | falla | no |
| P0 Producto · rediseño completo de la aplicación (comparativa profesional, UX, aprendizaje, gestión, gráficos) | 13 | 1 | 12 | 0 | 0 | 0 | Diseño desde la comparativa con las apps profesionales; capturas de cada pantalla comparadas con las de referencia, sin restos inútiles ni nada fijo en el código | sin medir | no |
| M1 Medidas · fases, cadena cinética y ritmo | 12 | 0 | 0 | 5 | 7 | 0 | Cada medida: fiable en la auditoría (ruido < variación) y sin depender de la cámara | — | — |
| M2 Medidas · pies y apoyos | 20 | 2 | 0 | 8 | 10 | 0 | Pasos y apoyos medidos en la mayoría de golpes; fiables en la auditoría | — | — |
| M3 Medidas · cuerpo | 15 | 2 | 0 | 6 | 7 | 0 | Fiables en la auditoría y sin depender de la cámara | — | — |
| M4 Medidas · raqueta, mano y empuñadura | 19 | 3 | 4 | 9 | 3 | 0 | Fiables o «no medible desde la tele» dicho; cara del impacto marcada como estimación | — | — |
| M5 Medidas · bola y situación del golpe | 18 | 0 | 0 | 8 | 10 | 0 | Cada situación con golpes suficientes o «pocos datos» dicho; diferencias solo por encima del ruido | ok | no |
| M6 Medidas · tipos de golpe | 11 | 2 | 5 | 4 | 0 | 0 | Recall por tipo con datos anotados | falla | no |
| M7 Medidas · contexto del punto | 7 | 1 | 2 | 2 | 2 | 0 | Resultado del punto coherente con el marcador; nombres y fechas correctos | falla | no |
| P1 Producto · contenido para copiar su golpe (Cópiala / Aprende) | 32 | 2 | 11 | 12 | 7 | 0 | Cada consigna con su medida, su fuente y su vídeo; examen interno R1-R25 pasado | — | — |
| P2 Producto · pantallas e informe | 18 | 0 | 5 | 7 | 6 | 0 | Capturas automáticas de todas las pantallas sin fallos; nada borrado de lo anterior | — | — |
| P3 Producto · validación automática | 6 | 0 | 2 | 4 | 0 | 0 | Cada medida y cada petición con una prueba automática y su umbral | — | — |
| P4 Producto · comparación con las apps profesionales | 5 | 3 | 2 | 0 | 0 | 0 | Cada diferencia con su decisión y su prueba | — | — |
| P5 Producto · escenarios y genericidad | 4 | 0 | 4 | 0 | 0 | 0 | Cada escenario de docs/escenarios_producto.md con su prueba | — | — |
| P6 Producto · móvil (descartado 15-11, #301: la aplicación es de PC) | 0 | 0 | 0 | 0 | 0 | 0 | Descartado por decisión del usuario (#301) | — | — |
| D Documentación y reglas de trabajo | 4 | 1 | 3 | 0 | 0 | 0 | Documentos al día con el código (prueba de enlaces y fechas) | — | — |

Lo que le falta a cada paquete de la Base para cerrarse:

- **B1**: prueba principal: Tiempo desde cero: aviso, Tomas de cámara: elena-rybakina-jessica-pegula-miami-2026-quarter-final: aviso, Tomas de cámara: tennis-yusipopen-final-sobolenko-rybakina-12-09-2026-1080r-5: aviso, Tomas de cámara: us-open-2026-r4-naomi-osaka-elena-rybakina: aviso, Tomas de cámara: zheng-qinwen-elena-rybakina: aviso, Tomas de cámara: zverev-alexander-sinner-jannik-indian-wells-2026-semi-final: aviso; peticiones sin comprobar o que fallan: #10, #14, #29, #75, #77, #125, #137, #230, #231, #237
- **B2**: peticiones sin comprobar o que fallan: #13, #225, #232, #265, #267
- **B3**: peticiones sin comprobar o que fallan: #30, #58, #138, #199, #200, #201, #202, #203, #204, #221
- **B4**: prueba principal: Golpes encontrados frente a F3Set (detector del análisis): aviso, Tipo de golpe frente a F3Set (anotado): aviso, Golpes inventados: precisión en F3Set ≥ 0.94: aviso, Cobertura del saque dicha en el informe: aviso; peticiones sin comprobar o que fallan: #23, #151, #155, #218, #219, #274
- **B5**: peticiones sin comprobar o que fallan: #41
- **B6**: peticiones sin comprobar o que fallan: #234
- **B7**: prueba principal: Nada pide revisión manual: aviso; peticiones sin comprobar o que fallan: #20, #31, #32, #40, #43, #45, #49, #50, #51, #66, #80, #81, #82, #119, #136, #139, #144, #145, #152, #160, #161, #220, #222, #226, #227, #229, #241, #242
- **B8**: peticiones sin comprobar o que fallan: #246, #247, #248, #249, #250, #251, #259, #260, #261, #262, #263, #264, #266, #269, #270
- **NN**: prueba principal: Equivalencia entre infraestructuras: aviso; peticiones sin comprobar o que fallan: #287, #288, #289, #292, #293, #294, #295, #307, #308, #309, #310, #311, #312, #313
- **P0**: prueba principal: Aplicación: rediseño : sin medir; peticiones sin comprobar o que fallan: #256, #257, #252, #258, #296, #298, #301, #302, #303, #304, #305, #306, #314
- **M5**: peticiones sin comprobar o que fallan: #5, #38, #55, #69, #70, #90, #91, #184
- **M6**: prueba principal: Tipo de golpe frente a F3Set (anotado): aviso, Tipo de golpe frente a F3Set: : sin medir; peticiones sin comprobar o que fallan: #16, #89, #130, #159, #186, #188, #207, #209, #210, #223, #224
- **M7**: prueba principal: Resultado del golpe coherente con el marcador \(#244\)$: sin medir, Lista de partidos: rival, torneo, ronda y fecha: aviso; peticiones sin comprobar o que fallan: #185, #187, #198, #244, #245

## Cada petición

| # | Petición | Paquete | Registro | Nivel | Lo que comprueba la auditoría |
|---|---|---|---|---|---|
| 1 | Derecha de Rybakina en sus 4 partidos completos, una vez y al final (10-10 17:27; 11-10 19 | B6 | HECHO | 3 comprobado en salidas | 26 comprobaciones: 26 ok |
| 4 | Responder de forma profesional a «¿qué hay que hacer para pegar como X?», con todas las po | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 203 comprobaciones: 6 aviso, 11 pocos datos, 186 ok; la peor: «6. Matriz del us |
| 5 | Taxonomía completa con todas las variantes (bola rápida/lenta, alta/baja, corta/profunda,  | M5 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 34 comprobaciones: 1 pocos datos, 33 ok; la peor: «Tu ejemplo: derecha paralela |
| 6 | Juego de pies: split step, primer paso, ajuste, reacción, recuperación (11-10 08:22, 19:23 | M2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 35 comprobaciones: 1 pocos datos, 34 ok; la peor: «3. Pies y desplazamiento · P |
| 7 | Empuñadura en la espera y al golpear (11-10 19:23) | M4 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 5 comprobaciones: 5 ok |
| 8 | Cuerdas y cara (suelo, valla lateral o trasera, ángulos, cierre muñeca–raqueta) en todas l | M4 | HECHO | 3 comprobado en salidas | 7 comprobaciones: 7 ok |
| 9 | Información, no tablas; profesional, «con sentido humano», nivel de las apps punteras (10- | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 10 comprobaciones: 1 aviso, 9 ok; la peor: «Tablas a la vista en «Conclusiones  |
| 10 | Ver los cambios en la prueba rápida, sin 1 h (12-10 17:32, 17:40) | B1 | HECHO | 2 comprobación que falla | 12 comprobaciones: 1 aviso, 11 ok; la peor: «Pruebas en este PC: test_auto_cycle» (todavía sin pruebas.xml) |
| 11 | Validar solo que las salidas reales tienen todo lo pedido y todos los casos del modelo y l | P3 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 191 comprobaciones: 6 aviso, 10 pocos datos, 175 ok; la peor: «6. Matriz del us |
| 12 | Validar cada medida con clips públicos anotados; el usuario no valida a mano (11-10 09:05, | P3 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «Validación con clips anotados (F3Set)» (no |
| 13 | Casos nominales, límite, esquina y error en fuentes, algoritmos, IA, procesado, rendimient | B2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 2 comprobaciones: 1 aviso, 1 ok; la peor: «Pruebas del código en este PC» (toda |
| 14 | Rendimiento: un partido en horas, no días (12-10 13:09) | B1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 12 comprobaciones: 9 aviso, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-pegu |
| 15 | Bajar y analizar vídeos de entrenadores de YouTube para aprender y encontrar huecos (12-10 | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «Vídeos de análisis de entrenadores (solo p |
| 16 | Distinguir por contexto (derecha junto a la red o volea) y cubrir las medias voleas (10-10 | M6 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 5 comprobaciones: 5 ok |
| 17 | Una entrada que se entienda sola: «no entiendo nada ni cómo usarla» (12-10 16:22) | P2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 11 comprobaciones: 1 pocos datos, 10 ok; la peor: «Tu ejemplo: derecha paralela |
| 18 | Herramienta Python cinemática 2D, 1 jugador y 1 golpe, parametrizable (10-10 17:27) | B7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 19 | Vídeos y salidas fuera del repo, rutas por configuración (10-10 17:27) | B7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 20 | Windows nativo sin NVIDIA ni WSL, ONNX en CPU o DirectML (10-10 17:27) | B7 | HECHO | 2 comprobación que falla | 13 comprobaciones: 10 aviso, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-pegula-miami-2026-quarter-final» (346 min para 112 min de vídeo  |
| 21 | Dos pasadas, barata y fina de ±1 s (10-10 17:27) | B7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 22 | Solo la cámara principal, sin repeticiones ni primeros planos (10-10 17:27) | B7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 23 | Seguir a la jugadora en los cambios de lado (10-10 17:27) | B4 | HECHO | 2 comprobación que falla | 7 comprobaciones: 2 aviso, 5 ok; la peor: «Identidad en los cambios de lado: tennis-yusipopen-final-sobolenko-rybakina-12-09-2026-1080r-5» ( |
| 24 | OCR del marcador y presión (10-10 17:27) | M7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 25 | Métricas por derecha: apoyo, base, rodillas, cadera, hombros, X-factor, codo, impacto, cad | M1 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 5 comprobaciones: 5 ok |
| 26 | Fases y cadena completa, del salto inicial a la terminación (10-10 17:27; 11-10 08:22) | M1 | HECHO | 3 comprobado en salidas | 8 comprobaciones: 8 ok |
| 27 | Agregados por partido y set, fatiga, ganadores y errores, presión (10-10 17:27) | M5 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 28 | Informe HTML con gráficos y esqueleto (10-10 17:27) | P2 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 29 | Fase 0: entorno y fps reales, con YOLO (10-10 17:27; 11-10 08:49) | B1 | HECHO | 2 comprobación que falla | 12 comprobaciones: 9 aviso, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-pegula-miami-2026-quarter-final» (346 min para 112 min de vídeo ≈ |
| 30 | Estado del arte: igual, mejor o peor que otras apps (10-10 17:40; 11-10 09:05, 18:06) | B3 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Comparativa con otras apps al día (docs/comparativa_apps.md)» (DESFASADO: modelos que nombra sin estar  |
| 31 | Procesado incremental al añadir vídeos (10-10 18:05) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_pipeline» (todavía sin pruebas.xml) |
| 32 | Ampliable a otros golpes y jugadores (10-10 18:07) | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_app_core» (todavía sin pruebas.xml) |
| 33 | Capturas de los mejores golpes de cada tipo y N imágenes de un golpe (10-10 18:12) | P2 | HECHO | 3 comprobado en salidas | 8 comprobaciones: 8 ok |
| 34 | Maqueta con datos inventados, con apoyos (10-10 18:13; 12-10 17:21) | P2 | HECHO | 1 construido, sin comprobar | no se comprueba en las salidas: maqueta (docs/maqueta-informe.html), no una salida |
| 35 | Medidas de la raqueta (altura, ángulos) en todo el golpe; qué miden los profesionales (11- | M4 | HECHO | 2 comprobación que falla | 10 comprobaciones: 1 aviso, 9 ok; la peor: «6. Matriz del usuario · Caída de la raqueta por debajo de la bola» (vista lateral de entrenamien |
| 36 | Mano y antebrazo, cierre de la muñeca (11-10 09:56, 10:19) | M4 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 ok |
| 37 | Prueba en local sin procesar 20 GB (11-10 09:02) | B7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 38 | Dirección y profundidad del golpe (11-10 17:24) | M5 | HECHO | 2 comprobación que falla | 6 comprobaciones: 1 pocos datos, 5 ok; la peor: «5. Bola, resultado y contexto · Bote: profundidad, anchura, dentro/fuera» (se mide (50% de  |
| 39 | Lado del fondo de la pista (11-10 17:32-17:33) | M5 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 40 | Scripts de instalación, uso rápido y completo, sin leer nada (11-10 18:06, 18:21) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_windows_scripts» (todavía sin pruebas.xml) |
| 41 | Exportación: cómo se ven y se graban (11-10 18:06; 19:01 «haz el punto 4») | B5 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 ok |
| 42 | Un golpe no son 8 pantallazos: vídeo y más (11-10 18:21) | P2 | HECHO | 3 comprobado en salidas | 11 comprobaciones: 11 ok |
| 43 | El PC no es servidor (11-10 18:27) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_local_only» (todavía sin pruebas.xml) |
| 44 | Sin vídeos del usuario, de entrenadores ni de otras jugadoras (11-10 19:37), salvo su entr | P1 | HECHO | 2 comprobación que falla | 11 comprobaciones: 2 aviso, 9 ok; la peor: «Vídeos de entrenamiento analizados» (todavía no hay vídeos de entrenamiento (se bajan en el PC c |
| 45 | Todo automático y completo: el usuario no revisa nada (11-10 09:05, 19:38; 12-10 11:41) | B7 | HECHO | 2 comprobación que falla | 8 comprobaciones: 1 aviso, 7 ok; la peor: «Nada pide revisión manual» (sin el índice de la aplicación (datos/tennisbio.db) ni la respuesta d |
| 46 | Sin PDF enorme y sin inventar datos (11-10 19:40) | P1 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 47 | Modelo técnico con fuentes; cómo saber si está completo (12-10 06:32) | P1 | HECHO | 2 comprobación que falla | 169 comprobaciones: 6 aviso, 10 pocos datos, 153 ok; la peor: «6. Matriz del usuario · Caída de la raqueta por debajo de la bola» (vista lat |
| 48 | Posición de la cabeza y altura del cuerpo al inicio y al final (11-10 19:48) | M3 | HECHO | 3 comprobado en salidas | 3 comprobaciones: 3 ok |
| 49 | No perder contexto ni sesión; registros automáticos (12-10 11:39-11:45) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_auto_cycle» (todavía sin pruebas.xml) |
| 50 | Progreso y monitorización visibles (12-10 14:37, 14:43) | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 1 aviso, 1 ok; la peor: «Pruebas en este PC: test_logs_progress» (todavía sin pruebas.xml) |
| 51 | El código de la prueba es el de los casos reales (12-10 14:37) | B7 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «Pruebas del código en este PC» (todavía no |
| 52 | Brave, no instalar Edge (12-10 16:48) | B7 | HECHO | 3 comprobado en salidas | 9 comprobaciones: 9 ok |
| 53 | No pasar de 100 a 0: conservar lo anterior (12-10 17:21) | P2 | HECHO | 2 comprobación que falla | 10 comprobaciones: 1 aviso, 9 ok; la peor: «Tablas a la vista en «Conclusiones (Panel y Comparativas)»» (1 tablas (el usuario pidió informac |
| 54 | Qué hace ella cuando la rival golpea, la bola cruza la red, bota y llega arriba (12-10 17: | M3 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 55 | Ver una bola cerca de la red y un apoyo cerrado con golpe paralelo (12-10 17:40) | M5 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 ok |
| 56 | Barras horizontales con la diferencia de altura de la cabeza (12-10 17:40) | M3 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 57 | Nada de gráficas de muchas líneas ni tablas sin frases (12-10 17:10) | P1 | HECHO | 2 comprobación que falla | 10 comprobaciones: 1 aviso, 9 ok; la peor: «Tablas a la vista en «Conclusiones (Panel y Comparativas)»» (1 tablas (el usuario pidió informac |
| 58 | La IA más moderna posible (11-10 09:05) | B3 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 19 comprobaciones: 19 ok |
| 59 | Diferencias solo por encima del error y en situaciones equivalentes (10-10 18:05) | M5 | HECHO | 3 comprobado en salidas | 6 comprobaciones: 6 ok |
| 64 | Todos los tipos de desplazamiento, del split step a la recuperación, con cada tipo de paso | M2 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 10 comprobaciones: 10 ok |
| 65 | El play del vídeo funciona (no solo un fotograma) (12-10 18:14, 21:03, 21:14) | P2 | HECHO | 3 comprobado en salidas | 11 comprobaciones: 11 ok |
| 66 | Fechas y duración en los registros (12-10 18:25) | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_logs_progress» (todavía sin pruebas.xml) |
| 67 | No borrar el trabajo hecho: lo complejo como extra (12-10 22:35; 13-10 05:48 p6) | P2 | HECHO | 2 comprobación que falla | 14 comprobaciones: 1 aviso, 13 ok; la peor: «Tablas a la vista en «Conclusiones (Panel y Comparativas)»» (1 tablas (el usuario pidió informa |
| 68 | La meta: mejorar mi derecha tomando la de X como base (12-10 22:25; 13-10 05:48 p5) | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 9 comprobaciones: 1 pocos datos, 8 ok; la peor: «Tu ejemplo: derecha paralela,  |
| 69 | Ejemplo: «derecha paralela, apoyo cerrado, parada, bola plana, lado derecho» (cómo lo hace | M5 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 pocos datos; la peor: «Tu ejemplo: derecha paralela, apoyo  |
| 70 | Las 2000 y pico combinaciones, usables y validadas (13-10 05:48 p2; 06:00) | M5 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 10 comprobaciones: 10 ok |
| 71 | El conocimiento de los vídeos de entrenadores en la web (12-10 21:31; 13-10 05:48 p3) | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 21 comprobaciones: 6 aviso, 15 ok; la peor: «R10 Armado completo cuando bota la |
| 72 | El conocimiento del chat (modelo técnico, taxonomía, matriz) implementado en la web, no so | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 170 comprobaciones: 6 aviso, 10 pocos datos, 154 ok; la peor: «6. Matriz del us |
| 73 | Revisar la web de arriba abajo para que aporte valor (13-10 05:48 p6) | P2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 23 comprobaciones: 1 aviso, 22 ok; la peor: «Tablas a la vista en «Conclusiones |
| 74 | ¿El análisis de las apps de pago y libres fue profundo o superficial? (13-10 05:48 p7) | P4 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#74); no se comprueba en las salidas: análisis documental (docs/comparativa_apps.md), no una salida |
| 75 | Velocidad: «10 golpes en 5 horas es absurdo» (13-10 05:48 p10) | B1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 12 comprobaciones: 9 aviso, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-pegu |
| 76 | «Un 50 % de golpes dudosos» (13-10 05:48 p10) | P3 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Golpes dudosos (duda sobre el golpe, no sobre una medida)» (183 de 435 del lado cercano (42%); motivos: |
| 77 | No lanzar pruebas de 6 h para validar (13-10 06:01) | B1 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_auto_cycle» (todavía sin pruebas.xml) |
| 78 | No depender de que al usuario se le ocurran funciones (13-10 06:09) | P5 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#78); no se comprueba en las salidas: proceso: Claude propone las funciones desde la matriz y los entrenadores |
| 79 | Vídeos de entrenamiento con otras cámaras, en un apartado aparte y marcado (12-10 21:31, 2 | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 2 comprobaciones: 1 aviso, 1 ok; la peor: «Vídeos de entrenamiento analizados»  |
| 80 | Encadenar solo la prueba y las comprobaciones; que Claude lo monitorice (12-10 22:43) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_auto_cycle» (todavía sin pruebas.xml) |
| 81 | Tamaño de la salida; comprobación sin gastar tokens (12-10 22:40) | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_output_places» (todavía sin pruebas.xml) |
| 82 | Dónde se graban las salidas, qué va a git, qué se reutiliza (12-10 22:47) | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_pipeline» (todavía sin pruebas.xml) |
| 83 | Árbol de ficheros generados y validados (12-10 22:25) | B7 | HECHO | 3 comprobado en salidas | 10 comprobaciones: 10 ok |
| 84 | Matriz §1 Cadena cinética (suelo → pelvis → separación → tronco → codo → muñeca) (12-10 21 | M1 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 10 comprobaciones: 10 ok |
| 85 | Matriz §2 Cuerpo (cabeza, brazos, tronco, piernas, pie de arrastre) | M3 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 12 comprobaciones: 2 aviso, 10 ok; la peor: «6. Matriz del usuario · Rodilla de |
| 86 | Matriz §3 Raqueta (bucle, caída, cara, trayectoria) | M4 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 12 comprobaciones: 1 aviso, 11 ok; la peor: «6. Matriz del usuario · Caída de l |
| 87 | Matriz §4 Apoyos (abierto, semiabierto, neutro o cerrado, salto, abierto extremo) | M2 | HECHO | 3 comprobado en salidas | 4 comprobaciones: 4 ok |
| 88 | Matriz §5 Pies (split, ajuste, cruzado, paso de ataque, recuperación) | M2 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 8 comprobaciones: 8 ok |
| 89 | Matriz §6 Modalidades (plano, liftado, cortado, botepronto, volea, 3 terminaciones) | M6 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 8 comprobaciones: 8 ok |
| 90 | Matriz §7 Adaptación a la bola (rápida, corta, alta, lateral) | M5 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 17 comprobaciones: 17 ok |
| 91 | Matriz §8 Dirección (cruzado, paralelo, dentro-fuera, dentro-dentro) | M5 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 ok |
| 92 | Matriz §9 Control (zona de impacto, relajación, equilibrio) | M3 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 4 comprobaciones: 1 aviso, 3 ok; la peor: «6. Matriz del usuario · Zona de impa |
| 93 | Matriz §10 Propiedades de la raqueta | P1 | HECHO | 1 construido, sin comprobar | — |
| 94 | Matriz §11 Cinemática cuantitativa (velocidad de raqueta, °/s, fuerza, rpm) | P1 | HECHO | 1 construido, sin comprobar | — |
| 95 | Matriz §12 Neuro y visión (latencia, mirada, EMG) | M3 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 ok |
| 96 | Matriz §13 Microbiomecánica (muñeca, codo, hombro) | P1 | HECHO | 1 construido, sin comprobar | — |
| 97 | Matriz §14 Fugas de energía (apertura prematura, casting, vector) | M1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 4 comprobaciones: 1 aviso, 3 ok; la peor: «6. Matriz del usuario · Liberación a |
| 98 | Matriz §15 Contexto y ambiente (superficie, aerodinámica) | M7 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 99 | Mejora 1 (entrenadores): líneas dibujadas sobre el fotograma | P1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 100 | Mejora 2: raqueta al lado del cuerpo o detrás de la espalda, y adónde apunta la punta | M4 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 ok |
| 101 | Mejora 3: altura y separación del codo | M3 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 102 | Mejora 4: punta de la raqueta respecto a la cabeza en el armado | M4 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 103 | Mejora 5: transferencia de peso en una frase | M2 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 104 | Mejora 6: empuje de piernas («bajar y subir») | M2 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 105 | Mejora 7: ritmo con la bola (caída al subir la bola) | M5 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 106 | Mejora 8: frenado de los hombros antes del contacto | M1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 107 | Mejora 9: caída por debajo de la bola | M4 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «6. Matriz del usuario · Caída de la raquet |
| 108 | Mejora 10: «gira mientras corre» | M2 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 109 | Mejora 11: frases con datos existentes (mano libre, terminación, base al terminar, desplaz | P1 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 4 comprobaciones: 4 ok |
| 110 | Mejora 12: «Lo que la distingue» (2-3 rasgos frente a la literatura, con vídeo) | P1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 111 | Mejora 13: consigna «para imitarla» y error que evita, por fase | P1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 112 | Mejora 14: clase descriptiva de estilo (`fh_style`) | P1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 113 | Mejora 15: examen interno con las afirmaciones de entrenadores (R1-R25) | P1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 19 comprobaciones: 5 aviso, 14 ok; la peor: «R10 Armado completo cuando bota la |
| 114 | Cuerpo respecto a la bola en cada momento (golpe rival, cruza la red, cae, bota, sube, gol | M3 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 115 | Cuánto baja y sube el cuerpo, con fotogramas y barras horizontales: de la espera al punto  | M3 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 116 | Distancia entre las piernas en los golpes: base y estabilidad (13-10 11:50) | M2 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 117 | Hacia dónde mira el tronco al terminar (valla lateral, de frente, girado) según el golpe ( | M3 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 118 | Validar cada medida de forma automática, no a mano: ¿técnica o ruido? (13-10 08:40-10:30) | P3 | HECHO | 2 comprobación que falla | 3 comprobaciones: 1 aviso, 2 ok; la peor: «forehand: medidas que dependen de la cámara (la cámara explica ≥ 10% de su variación)» (517 medid |
| 119 | Automatizar todo el ciclo en el PC: el usuario no lanza pruebas ni avisa (13-10 10:40, 11: | B7 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 2 comprobaciones: 2 aviso; la peor: «Orquestador: ejecutor vivo cuando hay trab |
| 120 | Vídeo a pantalla completa (13-10 12:00) | P2 | HECHO | 2 comprobación que falla | 10 comprobaciones: 1 aviso, 9 ok; la peor: «Tablas a la vista en «Conclusiones (Panel y Comparativas)»» (1 tablas (el usuario pidió informac |
| 121 | Ver lo que se pinta por separado, por grupos o una a una (13-10 12:00) | P2 | HECHO | 2 comprobación que falla | 10 comprobaciones: 1 aviso, 9 ok; la peor: «Tablas a la vista en «Conclusiones (Panel y Comparativas)»» (1 tablas (el usuario pidió informac |
| 122 | Web en 2 vistas principales y el resto en «Más», en dos grupos (funcional y técnico), sin  | P2 | HECHO | 2 comprobación que falla | 10 comprobaciones: 1 aviso, 9 ok; la peor: «Tablas a la vista en «Conclusiones (Panel y Comparativas)»» (1 tablas (el usuario pidió informac |
| 123 | Lo que se aprende en una sesión: plan de 3 prioridades en orden, foco externo por fase, de | P1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 124 | Hacia dónde mira el tronco y las manos en la espera, medidas fiables (13-10 13:00) | M3 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 ok |
| 125 | Velocidad, rendimiento y algoritmia antes del tramo largo nocturno (13-10 13:05) | B1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 12 comprobaciones: 9 aviso, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-pegu |
| 126 | Consignas con su número en «Cómo hacerlo tú» («baja unos 14 cm desde la espera, como ella» | P1 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 127 | Guía de primer uso, «empieza aquí» (13-10 14:00) | P2 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 128 | Glosario de términos (13-10 14:00) | P2 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 130 | Resto de derecha (devolver el saque) con todas sus variantes, en la matriz y en la aplicac | M6 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 12 comprobaciones: 12 ok |
| 131 | detectar impactos de bola por AUDIO (Chat, 10-10 17:27) | M5 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 132 | ángulos (golpe angulado) — repetido el 19-10 08:11: «golpe angulado ... te lo he dicho muc | M5 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 134 | prefiero una baseline completa a cerrar más golpes (Chat, 11-10 18:06) | B6 | HECHO | 3 comprobado en salidas | 7 comprobaciones: 7 ok |
| 135 | distancia al fondo, red (Chat, 11-10 19:23) | M5 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 136 | lo puedes añadir al contexto o fichero base? (Chat, 13-10 09:47) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_project_context» (todavía sin pruebas.xml) |
| 137 | hay algo que se pueda paralelizar ... threading (Chat, 13-10 18:31) | B1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 21 comprobaciones: 12 aviso, 9 ok; la peor: «Tiempo: elena-rybakina-jessica-peg |
| 138 | se puede hacer modelos hibridos de alguna manera? (Chat, 13-10 18:34) | B3 | HECHO | 2 comprobación que falla | 2 comprobaciones: 1 aviso, 1 ok; la peor: «Pruebas en este PC: test_hybrid_pose» (todavía sin pruebas.xml) |
| 139 | si se pierde calidad no tocamos nada (Chat, 14-10 20:08) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_speed_keeps_quality» (todavía sin pruebas.xml) |
| 140 | de la jugadora de fondo se sacan imagenes para la captura de datos en vista frontal? (Chat | P5 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#140); sin comprobación automática asignada |
| 141 | (punto 0) la imagen ... Estroboscópica ... no vale para nada; ... Sus pies en este golpe t | P2 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 142 | (punto 2) como se puede hacer una aplicacion profesional ... mas jugadores, mas golpes ... | P4 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#142); sin comprobación automática asignada |
| 143 | (punto 3) esta es una guia para la derecha de otra jugadora ... revisar si aplica todo (Ch | P1 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#143); sin comprobación automática asignada |
| 144 | (punto 4) hay tareas o schedulers ... salen terminales y se apagan solos (Chat, 17-10 09:4 | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_auto_cycle» (todavía sin pruebas.xml) |
| 145 | no quiero nada en la nube ni pagar ni nada (Chat, 17-10 10:09) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_local_only» (todavía sin pruebas.xml) |
| 146 | borra las carpetas de pruebas antiguas (Chat, 17-10 10:49) | B7 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 147 | la guia de ivanovic esta aplicada al 100 por 100? sobre todo los puntos 1 2 3 5 6 y 10 (Ch | P1 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#147); sin comprobación automática asignada |
| 148 | empieza por la maqueta de una fase (Chat, 17-10 13:05) | P2 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 149 | no se como validar eso lo tienes que hacer tu (Chat, 17-10 13:11) | P3 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 150 | estos son mas videos de youtube para analizar (3 enlaces) (Chat, 17-10 17:21) | P1 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 151 | como se separan los golpes (derecha, reves, saque, voleas), los jugadores, los partidos (C | B4 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 8 comprobaciones: 1 aviso, 7 ok; la peor: «Tipo de golpe frente a F3Set (anotad |
| 152 | como queda la estructura de directorios ... carpeta normalizada de los jugadores (Chat, 18 | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_library» (todavía sin pruebas.xml) |
| 153 | y analizo estos videos (2 enlaces de Olivari) (Chat, 18-10 11:19) | P1 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 155 | es fisicamente imposible que en un partido solo de 86 o 77 golpes ... no quiero que se pie | B4 | HECHO | 2 comprobación que falla | 13 comprobaciones: 1 aviso, 12 ok; la peor: «Golpes inventados: precisión en F3Set ≥ 0.94» (sin recuento de F3Set (recall_validation_detecto |
| 156 | como sabes la identidad de la jugadora y porque hay fallos? porque no buscas en la web de  | P5 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#156); sin comprobación automática asignada |
| 157 | bola corta baja cerca de la red (Chat, 19-10 08:11) | M5 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 158 | bola corta alta cerca de la red (Chat, 19-10 08:11) | M5 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 159 | volea a media pista con el golpe de fondo derecha o reves (sin ser empuñadura de volea) (C | M6 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 2 comprobaciones: 2 ok |
| 160 | la app que hiciste completa como se arranca, se puede usar ahora? (Chat, 19-10 08:11) | B7 | HECHO | 2 comprobación que falla | 6 comprobaciones: 6 aviso; la peor: «Pruebas en este PC: test_app_core» (todavía sin pruebas.xml) |
| 161 | como se enlazan los partidos de una jugadora ... tienen que estar el analisis junto (Chat, | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_library» (todavía sin pruebas.xml) |
| 162 | Galerías ordenadas por calidad de captura, representatividad y resultado del punto (CLAUDE | P2 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#162); sin comprobación automática asignada |
| 163 | Final del armado (máximo giro, raqueta más atrás) (Matriz (literatura), §1) | M1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 5 comprobaciones: 1 pocos datos, 4 ok; la peor: «1. Fases · Final del armado (m |
| 164 | Final de la extensión (Matriz (literatura), §1) | M1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 3 comprobaciones: 1 pocos datos, 2 ok; la peor: «1. Fases · Final de la extensi |
| 165 | Giro de cadera y de hombros al final del armado (Matriz (literatura), §2) | M1 | HECHO | 3 comprobado en salidas | 5 comprobaciones: 5 ok |
| 166 | Separación cadera–hombros (X-factor) (Matriz (literatura), §2) | M1 | HECHO | 3 comprobado en salidas | 3 comprobaciones: 3 ok |
| 167 | Cabeza quieta tras el impacto (Matriz (literatura), §2) | M3 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 5 comprobaciones: 3 aviso, 2 ok; la peor: «Medida · stroke.head_still_after_cm  |
| 168 | Hombros más girados que la cadera en el impacto (Matriz (literatura), §2) | M1 | HECHO | 3 comprobado en salidas | 3 comprobaciones: 3 ok |
| 169 | Transferencia de peso del armado al impacto (Matriz (literatura), §2) | M2 | HECHO | 3 comprobado en salidas | 3 comprobaciones: 3 ok |
| 170 | Empuje de piernas («bajar y subir») (Matriz (literatura), §2) | M2 | HECHO | 3 comprobado en salidas | 6 comprobaciones: 6 ok |
| 171 | Primer paso: tipo (gravity, jab, pivot, counter, cruzado, lateral) (Matriz (literatura), § | M2 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 ok |
| 172 | Cada paso nombrado: lateral (sin cruzar), cruzado, de carrera, hacia delante, hacia atrás, | M2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 5 comprobaciones: 2 aviso, 3 ok; la peor: «Medida · footwork.adjustment_steps · |
| 173 | Frenado: último paso largo con caída de la velocidad (Matriz (literatura), §3) | M2 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 174 | Patada atrás (tijera) tras el impacto (Matriz (literatura), §3) | M2 | HECHO | 3 comprobado en salidas | 2 comprobaciones: 2 ok |
| 175 | Recuperación: tipo de cada paso de vuelta, cuándo empieza (Matriz (literatura), §3) | M2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 4 comprobaciones: 1 aviso, 3 ok; la peor: «Medida · footwork.recovery_start_s · |
| 176 | Nuevo split step antes del siguiente golpe de la rival (Matriz (literatura), §3) | M2 | FALTA | 0 sin construir | SIN HACER según el registro (#176, docs/peticiones_usuario.md) |
| 177 | Orientación del pie (talón → dedo gordo respecto a la línea de fondo) en el armado y el im | M2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 7 comprobaciones: 3 falta, 2 aviso, 2 ok; la peor: «Medida · impact.back_foot_a |
| 178 | Pivote sobre la punta del pie de atrás (talón arriba, punta apoyada) (Matriz (literatura), | M2 | HECHO | 3 comprobado en salidas | 4 comprobaciones: 4 ok |
| 179 | Raqueta al lado del cuerpo o por detrás de la espalda en el armado (debate WTA/ATP) (Matri | M4 | HECHO | 3 comprobado en salidas | 3 comprobaciones: 3 ok |
| 180 | Retraso de la muñeca (lag) (Matriz (literatura), §4) | M1 | HECHO | 3 comprobado en salidas | 6 comprobaciones: 6 ok |
| 181 | Cara en el impacto (Matriz (literatura), §4) | M4 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 3 comprobaciones: 1 aviso, 2 ok; la peor: «Medida · impact.face_tilt · fiabilid |
| 182 | Velocidad de la raqueta relativa entre golpes (Matriz (literatura), §4) | M4 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#182); sin comprobación automática asignada |
| 183 | Posición de la mano en el mango (Matriz (literatura), §4) | M4 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#183); sin comprobación automática asignada |
| 184 | Altura de la bola en su vuelo, bote, punto más alto; contacto subiendo / arriba / cayendo  | M5 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 5 comprobaciones: 1 aviso, 4 ok; la peor: «Medida · stroke.contact_vs_top · fia |
| 185 | Longitud del peloteo (Matriz (literatura), §5) | M7 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#185); sin comprobación automática asignada |
| 186 | Resto, globo, dejada, volea, subida a la red (Matriz (literatura), §5) | M6 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#186); sin comprobación automática asignada |
| 187 | Ganador / error (forzado o no) (Matriz (literatura), §5) | M7 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#187); sin comprobación automática asignada |
| 188 | Resto de primer o de segundo saque (Matriz (literatura), §5b) | M6 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#188); sin comprobación automática asignada |
| 189 | «Cómo» de la fase 1: «mirando la raqueta de la rival» (YouTube, 18-10 Olivari 4) | P1 | FALTA | 0 sin construir | SIN HACER según el registro (#189, docs/peticiones_usuario.md) |
| 190 | Clase de forma del armado: bucle verdadero, loop falso, recto atrás; tendencia «punta arri | M4 | PARCIAL | 2 comprobación que falla | sus comprobaciones se cumplen, pero sigue a medias (ver docs/peticiones_usuario.md); 2 comprobaciones: 2 ok |
| 191 | Alarmas por golpe: cara al cielo, punta hacia la red tras el giro, pausa arriba, caída baj | M4 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#191); sin comprobación automática asignada |
| 192 | Terminación «hacia adelante», «la mano libre recoge la raqueta», codo al terminar (Guía Iv | M3 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 4 comprobaciones: 1 aviso, 3 ok; la peor: «Medida · class.finish · fiabilidad»  |
| 193 | Mano libre en la aceleración y el impacto (pliegue, que no cruce) (Guía Ivanovic, hueco 10 | M3 | FALTA | 0 sin construir | SIN HACER según el registro (#193, docs/peticiones_usuario.md) |
| 194 | «Sus principios» (5-6 frases) y «Lo que la distingue» (Guía Ivanovic, hueco 13) | P1 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#194); sin comprobación automática asignada |
| 195 | Fuentes en COACH: Iino y Kojima 2001, Bahamonde y Knudson 2003, Kawamoto 2019, LTA, Wulf,  | P1 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#195); sin comprobación automática asignada |
| 196 | Medidas de lado: codo por delante de la cadera, inclinación del tronco en la espera (Guía  | M2 | FALTA | 0 sin construir | SIN HACER según el registro (#196, docs/peticiones_usuario.md) |
| 197 | Progresión por etapas sin calendario y paso a pista (Guía Ivanovic, hueco 19) | P1 | FALTA | 0 sin construir | SIN HACER según el registro (#197, docs/peticiones_usuario.md) |
| 198 | Tiempo entre puntos (rutina) bajo presión (Guía Ivanovic, hueco 20) | M7 | FALTA | 0 sin construir | SIN HACER según el registro (#198, docs/peticiones_usuario.md) |
| 199 | Bote: GBDT/CatBoost sobre la trayectoria (Estado del arte, 13-10) | B3 | HECHO | 2 comprobación que falla | 2 comprobaciones: 1 aviso, 1 ok; la peor: «Pruebas en este PC: test_candidates» (todavía sin pruebas.xml) |
| 200 | Pista: TennisCourtDetector (14 puntos) + refinado (Estado del arte, 13-10) | B3 | HECHO | 2 comprobación que falla | 4 comprobaciones: 2 aviso, 2 ok; la peor: «Pruebas en este PC: test_candidates» (todavía sin pruebas.xml) |
| 201 | Marcador: rapidocr 3.x con PP-OCRv5 (Estado del arte, 13-10) | B3 | HECHO | 2 comprobación que falla | 2 comprobaciones: 1 aviso, 1 ok; la peor: «Pruebas en este PC: test_candidates» (todavía sin pruebas.xml) |
| 202 | Bola: probar WASB (Estado del arte, 13-10) | B3 | HECHO | 2 comprobación que falla | 3 comprobaciones: 1 aviso, 2 ok; la peor: «Pruebas en este PC: test_candidates» (todavía sin pruebas.xml) |
| 203 | 3D: prueba A/B con MotionAGFormer (Estado del arte, 13-10) | B3 | HECHO | 2 comprobación que falla | 3 comprobaciones: 1 aviso, 2 ok; la peor: «Pruebas en este PC: test_trunk3d» (todavía sin pruebas.xml) |
| 204 | Golpe: clasificador aprendido con F3Set (E2E-Spot/F3ED) (Estado del arte, 13-10) | B3 | HECHO | 2 comprobación que falla | 10 comprobaciones: 2 aviso, 8 ok; la peor: «Pruebas en este PC: test_spotting» (todavía sin pruebas.xml) |
| 205 | Volumen: unos 400 golpes con 4 partidos (Comparativa apps, §4.3) | B4 | HECHO | 3 comprobado en salidas | 1 comprobaciones: 1 ok |
| 206 | Validación de cuerdas y 3D con referencia real (Comparativa apps, §4.4) | M4 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#206); sin comprobación automática asignada |
| 207 | Golpes: sin volea, remate ni cortado (Comparativa apps, §3 Peor) | M6 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#207); sin comprobación automática asignada |
| 208 | Lógica duplicada JS/Python: calcular una vez en Python (Revisión completa, §2 fallo 17) | P2 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#208); sin comprobación automática asignada |
| 209 | Passing y globo (Revisión completa, §3 B) | M6 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#209); sin comprobación automática asignada |
| 210 | Dejada (bote muy corto en campo rival) (Revisión completa, §3 B) | M6 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#210); sin comprobación automática asignada |
| 211 | CHECKS de la mano en el armado da por hecho que va por debajo del hombro (Auditorías 17-10 | M4 | FALTA | 0 sin construir | SIN HACER según el registro (#211, docs/peticiones_usuario.md) |
| 212 | Grados de estimaciones poco fiables como objetivo (cara en el impacto) (Auditorías 17-10,  | M4 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 5 comprobaciones: 1 aviso, 4 ok; la peor: «Medida · impact.face_tilt · fiabilid |
| 213 | Textos COACH (el porqué con fuente) en todas las claves de la lección (Auditorías 17-10, t | P1 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#213); sin comprobación automática asignada |
| 214 | Fuentes de Ivanovic §3 #17 (Auditorías 17-10, técnica #18) | P1 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#214); sin comprobación automática asignada |
| 215 | Armado «antes» o «al» bote según el sitio (Auditorías 17-10, técnica #22) | M5 | HECHO | 3 comprobado en salidas | 3 comprobaciones: 3 ok |
| 216 | Pendiente de la guía: punta arriba/codo alto, terminación hacia adelante, codo libre (Audi | M4 | FALTA | 0 sin construir | SIN HACER según el registro (#216, docs/peticiones_usuario.md) |
| 217 | Documentos desactualizados (aprendido_entrenadores §2 y §4) (Auditorías 17-10, técnica #26 | D | FALTA | 0 sin construir | SIN HACER según el registro (#217, docs/peticiones_usuario.md) |
| 218 | La fuente son los partidos: que funcione la vista de fondo en los dos lados, que funcionen | B4 | HECHO | 2 comprobación que falla | 25 comprobaciones: 4 aviso, 21 ok; la peor: «Golpes del fondo: tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5» (161 de sus 359 |
| 219 | Las tomas de la cámara de fondo cuentan para los dos lados: golpes del fondo contados y co | B4 | HECHO | 2 comprobación que falla | 13 comprobaciones: 2 aviso, 11 ok; la peor: «Golpes del fondo: tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5» (161 de sus 359 |
| 220 | Almacenamiento definitivo: árbol por jugador, partido y golpe; nombres, colisiones y todos | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_library» (todavía sin pruebas.xml) |
| 221 | Detectar golpes con modelos entrenados, como las apps profesionales, no con reglas a mano  | B3 | HECHO | 2 comprobación que falla | 10 comprobaciones: 3 aviso, 7 ok; la peor: «Pruebas en este PC: test_spotting» (todavía sin pruebas.xml) |
| 222 | Un clic por partido para decir quién es ella (19-10 19:57) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_identity_click» (todavía sin pruebas.xml) |
| 223 | Revés y derecha cortados (20-10 06:33) | M6 | FALTA | 0 sin construir | SIN HACER según el registro (#223, docs/peticiones_usuario.md) |
| 224 | Saques: plano, cortado o kick; primero o segundo (20-10 07:30) | M6 | FALTA | 0 sin construir | SIN HACER según el registro (#224, docs/peticiones_usuario.md) |
| 225 | La aplicación no se cuelga ni ralentiza el PC (24-10 10:22-10:47) | B2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 4 comprobaciones: 3 aviso, 1 ok; la peor: «Pruebas en este PC: test_app_window» |
| 226 | Lista de partidos profesional: nombres normalizados, torneo, ronda, fecha, fotos; sin prue | B7 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «Lista de partidos: rival, torneo, ronda y  |
| 227 | Pantalla completa en la aplicación (24-10 10:36) | B7 | HECHO | 2 comprobación que falla | 1 comprobaciones: 1 aviso; la peor: «Pruebas en este PC: test_app_window» (todavía sin pruebas.xml) |
| 229 | Renombrar el vídeo no rompe nada; el partido se identifica por su contenido (25-10 13:21-1 | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas en este PC: test_library» (todavía sin pruebas.xml) |
| 230 | Uso de CPU, RAM, iGPU y disco por etapa (mín, media, máx) y aprovechar el equipo (26-10 12 | B1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 14 comprobaciones: 11 aviso, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-peg |
| 231 | Un partido no puede tardar el doble sin saber la causa; la etapa de tomas lenta (26-10 11: | B1 | HECHO | 2 comprobación que falla | 19 comprobaciones: 10 aviso, 6 pocos datos, 3 ok; la peor: «Tiempo: elena-rybakina-jessica-pegula-miami-2026-quarter-final» (346 min para 11 |
| 232 | Ningún proceso que se pueda colgar sin probar; la exportación del revés se colgó (27-10 09 | B2 | HECHO | 2 comprobación que falla | 5 comprobaciones: 2 aviso, 3 ok; la peor: «Pruebas en este PC: test_no_unbounded_calls» (todavía sin pruebas.xml) |
| 233 | Una referencia completa y medida antes de validar nada (26-10 11:09) | B6 | HECHO | 3 comprobado en salidas | 7 comprobaciones: 7 ok |
| 234 | Prueba de valor de la aplicación con los datos reales (27-10 07:21) | B6 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 3 comprobaciones: 1 aviso, 2 ok; la peor: «Aplicación: análisis en su índice» ( |
| 235 | Cadena cinética, footwork y timing: lo que define el golpe (27-10 09:33) | M1 | HECHO | 3 comprobado en salidas | 5 comprobaciones: 5 ok |
| 236 | Huellas numeradas sobre los pies y patrones de pasos (27-10 09:38) | M2 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 4 comprobaciones: 1 aviso, 3 ok; la peor: «Medida · footwork.adjustment_steps · |
| 237 | El PC empieza cada trabajo al momento (GitHub Actions), sin esperas de 10-40 min (27-10 10 | B1 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 aviso; la peor: «Orquestador: ejecutor vivo cuando hay trab |
| 238 | La validación es siempre automática; el usuario no valida la aplicación (27-10 11:42) | P3 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#238); sin comprobación automática asignada |
| 239 | No se descarta ninguna petición (27-10 11:42) | D | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 240 | Comparar la aplicación con las profesionales una vez estén los golpes (27-10 11:42) | P4 | FALTA | 0 sin construir | SIN HACER según el registro (#240, docs/peticiones_usuario.md) |
| 241 | Aplicación genérica: jugadores, golpes y partidos por configuración, nada fijo en el códig | B7 | HECHO | 2 comprobación que falla | 2 comprobaciones: 2 aviso; la peor: «Pruebas del código en este PC» (todavía no se han ejecutado aquí (pruebas.log)) |
| 242 | Flujo de la aplicación: añadir N partidos, elegir la persona, jugadores masculinos y femen | B7 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 6 comprobaciones: 6 aviso; la peor: «Pruebas en este PC: test_app_core» (todaví |
| 243 | Todos los escenarios del producto los contempla Claude sin esperar a que se pidan (27-10 1 | P5 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#243); sin comprobación automática asignada |
| 244 | Resultado del punto creíble (hoy 2 golpes ganadores en 191 derechas) (prueba de valor 27-1 | M7 | PARCIAL | 2 comprobación que falla | ninguna comprobación de esta ejecución la cubre (^Resultado del golpe coherente con el marcador \(#244\)) |
| 245 | Rivales, fechas y rondas bien escritos en el informe (prueba de valor 27-10) | M7 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «Lista de partidos: rival, torneo, ronda y  |
| 246 | Un único orquestador: mismo código y misma fuente de datos para la aplicación y el chat; m | B8 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 aviso; la peor: «Orquestador: prueba de extremo a extremo»  |
| 247 | No lanzar los partidos completos con fallos conocidos: arreglar todo antes (Chat, 09-11) | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#247); sin comprobación automática asignada |
| 248 | Velocidad sin perder calidad ni puntuación: un partido de 3,5 h desde cero en una noche (≤ | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#248); sin comprobación automática asignada |
| 249 | Parar el PC a distancia al momento, sin tener que apagarlo (Chat, 09-11) | B8 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 aviso; la peor: «Orquestador: prueba de extremo a extremo»  |
| 250 | Si se acaban los tokens se puede apagar todo y seguir después sin perder nada (Chat, 10-11 | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#250); sin comprobación automática asignada |
| 251 | Tareas nuevas asociadas a peticiones y al plan, encadenadas sin olvidarse (Chat, 10-11) | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#251); sin comprobación automática asignada |
| 252 | Rehacer la aplicación por completo como una profesional: comparativa a fondo con las apps  | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#252); sin comprobación automática asignada |
| 253 | Lo marcado como histórico en `docs/estado_proyecto.md` debe estar contemplado: hecho, en u | D | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 254 | Validar los giros del tronco (cadera, hombros, X-factor 2D y 3D) con una referencia: vista | M3 | FALTA | 0 sin construir | SIN HACER según el registro (#254, docs/peticiones_usuario.md) |
| 255 | Plano del swing: raqueta al lado o detrás del cuerpo en el armado (Vídeos de entrenadores, | M4 | FALTA | 0 sin construir | SIN HACER según el registro (#255, docs/peticiones_usuario.md) |
| 256 | Modelo de calidad de la aplicación como un cubo: dominio (taxonomía del golpe, situaciones | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#256); sin comprobación automática asignada |
| 257 | Comparativa a fondo y catalogada con todo lo que existe: apps profesionales (Hawk-Eye/Tenn | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#257); sin comprobación automática asignada |
| 258 | Partidos y jugadores automáticos desde un nombre de fichero mínimo: normalizar los nombres | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#258); sin comprobación automática asignada |
| 259 | Saber dónde se va el tiempo de cada etapa, medido desde cero, y demostrar con medidas si c | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#259); sin comprobación automática asignada |
| 260 | Revisar de verdad todo el bloque Base, no solo la velocidad: en cada tarea, si su prueba m | B8 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 261 | Que no se quede abierta en la pantalla del PC una ventana vacía de PowerShell mientras tra | B8 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 1 comprobaciones: 1 pocos datos; la peor: «Ninguna ventana vacía del análisis e |
| 262 | El análisis completo de los 6 partidos se lanza solo con su aprobación (dura mucho): Claud | B8 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 263 | Antes de los 6 partidos: el código de la base es el último y está subido; el análisis es d | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#263); sin comprobación automática asignada |
| 264 | Que no vuelvan a pasar fallos de este tamaño sin que se vean (Chat, 12-11, tras R17, el de | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#264); sin comprobación automática asignada |
| 265 | Gestión de errores y tolerancia a fallos definida por niveles de criticidad, como en las a | B2 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#265); sin comprobación automática asignada |
| 266 | Estado actual y hacer en paralelo todo lo que se pueda para acabar pronto, antes del análi | B8 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#266); sin comprobación automática asignada |
| 267 | Explicar cómo se ha llegado a una situación tan mala en la aplicación (Chat, 13-11) | B2 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 268 | Analizar qué haría falta para que toda la aplicación corra en la nube y el usuario solo te | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#268); sin comprobación automática asignada |
| 270 | Qué tipo de cosas quedan de la Base antes de los 6 partidos (fallos graves, medios, leves, | B8 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 271 | ¿Cerrar todo con la forma de trabajar actual y después pasar a la nube, o pasar a la nube  | N | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 272 | Cómo se trabajaría en la nube de pago y cuánto costaría; que sea autónomo (Claude lo hace  | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#272); sin comprobación automática asignada |
| 273 | Cómo avanzar con la prueba de concepto de la nube en paralelo; si los proveedores propuest | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#273); sin comprobación automática asignada |
| 274 | Arreglar el fundido (R22) y lanzar F3Set v18 sin esperar; qué pasa con lo que está en marc | B4 | PARCIAL | 2 comprobación que falla | a medias según el registro (ver docs/peticiones_usuario.md); 3 comprobaciones: 3 aviso; la peor: «Golpes inventados: precisión en F3Set ≥ 0. |
| 275 | **Parar todo el PC y rehacer el plan entero en Modal, con gasto 0** («para todo el pc en l | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#275); sin comprobación automática asignada |
| 276 | R22 (F3Set pierde 2 golpes y da 3 identidades al revés frente a v15): el usuario no sabe d | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#276); sin comprobación automática asignada |
| 277 | Una prueba corta antes de un partido entero en la nube («¿tiene sentido hacer un smoke tes | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#277); sin comprobación automática asignada |
| 278 | La aplicación completa no puede quedarse parada esperando al crédito del mes: «no puedo es | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#278); sin comprobación automática asignada |
| 279 | Uno o dos partidos nuevos al mes no es una solución válida para la aplicación (Chat, 14-11 | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#279); sin comprobación automática asignada |
| 280 | El coste tiene que seguir siendo 0 € (Chat, 14-11; confirma #272) | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#280); sin comprobación automática asignada |
| 281 | «Haz el 1»: el paso 8, encadenar sin depender de una sesión: una cola de trabajos de la nu | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#281); sin comprobación automática asignada |
| 282 | Nada puede pararse: «no puedo estar parado medio mes»; la Base tiene que poder cerrarse ya | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#282); sin comprobación automática asignada |
| 283 | La arquitectura y la infraestructura de la nube tienen que cumplir los requisitos (0 €, si | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#283); sin comprobación automática asignada |
| 284 | «El PC no se usa» (Chat, 14-11): ni para cerrar la Base; todo va en la nube gratuita | N | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 285 | Guía detallada para configurar la otra nube (Kaggle), si de verdad cumple todos los requis | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#285); sin comprobación automática asignada |
| 286 | «Sí, reescribe los criterios»: B1, B7 y B8 de la Base, para la nube (Chat, 14-11) | N | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 287 | **Fallo crítico: el código de la nube sigue basado en el PC.** «Si estamos usando infra cl | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#287); sin comprobación automática asignada |
| 288 | «Yo no te puedo dar el visto bueno técnicamente»: las decisiones técnicas se toman con pru | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#288); sin comprobación automática asignada |
| 289 | **Código híbrido: N tipos de infraestructura por configuración y descubrimiento** (PC, nub | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#289); sin comprobación automática asignada |
| 290 | El usuario canceló las versiones 7 y 8 atascadas en Kaggle y **autoriza a Claude a borrar  | N | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 291 | «¿No habías hecho en GitHub una cola para la gestión asíncrona de todas las tareas? No pue | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#291); sin comprobación automática asignada |
| 292 | «¿Tienes claro que todo el código usado no tiene condicionales del PC como lo que has vist | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#292); sin comprobación automática asignada |
| 293 | «¿Las fases y etapas del análisis de un partido no cambian? Se han hecho sobre un PC con W | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#293); sin comprobación automática asignada |
| 294 | «¿Todo el estado del arte que hemos visto no lo tienes que repetir desde 0? ¿Realmente lo  | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#294); sin comprobación automática asignada |
| 295 | «¿La nube nativa no iría antes que el resto de partidos? Dejar los 2 de ahora avanzar y ac | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#295); sin comprobación automática asignada |
| 296 | «¿El rediseño de la app no iría antes de la app web en la nube, para no tirar trabajo?» (C | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#296); sin comprobación automática asignada |
| 297 | «Del plan Base, con los partidos analizados estos días, ¿se puede hacer en la nube el rest | N | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#297); sin comprobación automática asignada |
| 298 | «¿Se puede empezar P0 y N en la nube de Claude si lo del punto 1 se puede hacer?» (Chat, 1 | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#298); sin comprobación automática asignada |
| 299 | Preguntar en lenguaje natural sobre su derecha y sus partidos («¿por qué falla más la dere | P4 | FALTA | 0 sin construir | SIN HACER según el registro (#299, docs/peticiones_usuario.md) |
| 300 | Muñeco 3D del golpe que se gira para verlo desde cualquier lado (hueco de la comparativa # | P4 | FALTA | 0 sin construir | SIN HACER según el registro (#300, docs/peticiones_usuario.md) |
| 301 | «Los vídeos se suben desde el PC, no desde el móvil. Y la web se ve tanto en PC como en mó | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#301); sin comprobación automática asignada |
| 302 | «La maqueta no vale para nada: 0 profesional, 0 funciones válidas. ¿Has revisado todo lo q | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#302); sin comprobación automática asignada |
| 303 | «Mi listado de 15 puntos o el listado de la derecha de Ivanovic, ¿está en la app de alguna | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#303); sin comprobación automática asignada |
| 304 | «Haz lo mismo con este otro canal: youtube.com/@thetennismentor (muchos shorts y unos con  | P0 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 305 | «No sé cómo validar la maqueta yo... Es una tarea que tienes que hacer tú: si cumple los r | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#305); sin comprobación automática asignada |
| 306 | «Este vídeo y los gráficos están muy bien: youtube.com/shorts/WfvYEYP-QWk» (Chat, 15-11) | P0 | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#306); sin comprobación automática asignada |
| 307 | «Puedes usar Sapiens2» (Chat, 15-11, respuesta a la licencia de Sapiens2: prohíbe el «proc | NN | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
| 308 | «¿Porqué has estado parado y no has encolado trabajos?» (Chat, 21-11, tras ver las 2 sesio | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#308); sin comprobación automática asignada |
| 309 | «Sí, haz eso» (Chat, 21-11, tras «¿por qué crees que la nube nativa ya está y no merece la | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#309); sin comprobación automática asignada |
| 310 | «Nunca se acaba el análisis de la nube» y «Sí. Y avanza en paralelo. Ni siquiera sé si la  | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#310); sin comprobación automática asignada |
| 311 | «Sí, pero es lo de siempre. Haces pronóstico que no se cumple y es todo inventado» y «Llev | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#311); sin comprobación automática asignada |
| 312 | «Sí» al orden propuesto de lo que se puede hacer en la nube de Claude (Chat, 22-11): 1 pru | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#312); sin comprobación automática asignada |
| 313 | «Me tienes que ayudar con esto: no sé la respuesta. Lo que sea mejor y más efectivo y efic | NN | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#313); sin comprobación automática asignada |
| 314 | «En la app de PC, ¿has hecho algo útil? Está todo mal y sin sentido y no se puede usar: sa | P0 | FALTA | 0 sin construir | SIN HACER según el registro (#314, docs/peticiones_usuario.md) |
| 315 | «Haz todo continuado todas las tareas posibles hasta acabar el plan validado al 100 % auto | D | PARCIAL | 1 construido, sin comprobar | A MEDIAS según el registro (#315); sin comprobación automática asignada |
| 269 | Estado y progreso: cuánto falta para lanzar los 6 partidos, qué hay en marcha y pendiente  | B8 | HECHO | 1 construido, sin comprobar | sin comprobación automática asignada |
