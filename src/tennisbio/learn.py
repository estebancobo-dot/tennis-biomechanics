"""«Aprende su derecha»: the forehand of the player as a template the user can copy.

The structure is the one of professional coaching apps (Sportsbox P-positions, ITF coaching
manuals): the stroke split into positions, each with 3-5 checkpoints; for each checkpoint her
measured value (from her strokes of the chosen situation), what to do, the typical mistake and a
drill. The coaching text (cue, mistake, drill, what changes in each situation) is coaching knowledge
(ITF / Crespo-Reid, Elliott, Tennis Australia, coaches' analyses of her forehand), never her data:
the report marks it as such. Her values always come from her strokes, with how many back them.

Every item of the user's master matrix (docs/matriz_cobertura.md, section 6) is attached to a
checkpoint, to a situation or to the list of what TV cannot measure, so nothing of it is left out.
"""
from __future__ import annotations

SOURCE = "Conocimiento de entrenadores (ITF, Tennis Australia, análisis de entrenadores de su derecha)"

# checkpoint: key (flattened stroke value), label, unit, decimals, how her value reads, cue (what to do),
# mistake, drill, matrix items it covers
def cp(key, label, unit, dec, read, cue, mistake, drill, covers=()):
    return {"key": key, "label": label, "unit": unit, "dec": dec, "read": read, "cue": cue, "mistake": mistake,
            "drill": drill, "covers": list(covers)}


PHASES = [
    {"id": "ready", "title": "1 · Espera y split step", "focus": "Aterriza del split step justo cuando oigas el golpe de la rival.", "when": "Cuando la rival golpea: pequeño salto y aterrizaje con los dos pies.",
     "checkpoints": [
         cp("footwork.split_landing_vs_opp_s", "Aterrizaje del split step", "s", 2,
            "segundos después del golpe de la rival (≈ 0 = aterriza justo cuando la rival golpea)",
            "Salta un poco antes de que la rival golpee y aterriza justo cuando golpea: así sales hacia la bola en cuanto sabes dónde va.",
            "Saltar tarde (aterrizar cuando la bola ya viene) o no saltar: el primer paso sale tarde.",
            "Con un compañero: di «ya» en voz alta cuando golpee y aterriza en ese instante; 10 bolas, luego sin hablar.",
            ["Split step", "Latencia de reacción al golpe de la rival"]),
         cp("ready.hip_height", "Altura de la cadera en la espera", "%", 0, "% de su altura (más bajo = rodillas más flexionadas)",
            "Rodillas flexionadas y peso en la parte delantera de los pies, listo para salir.",
            "Esperar de pie con las piernas rectas.", "Sombras: posición de espera 5 s, split step y salida lateral; 3 series de 8.",
            ["Carga: flexión de rodillas"]),
         cp("ready.base_width", "Anchura de los pies en la espera", "%", 0, "% de su altura entre tobillos",
            "Pies algo más separados que los hombros.", "Pies juntos: no puedes empujar hacia ningún lado.",
            "Marca en el suelo la anchura de tus hombros y espera con los pies un poco por fuera.", []),
         # 06-12 (#196): the trunk's forward lean in the ready position, seen only from the side (her practice videos)
         cp("practice.trunk_lean_ready_deg", "Tronco en la espera (vista lateral, entreno)", "°", 0, "° (+ hacia delante)",
            "En la espera, el tronco algo inclinado hacia delante, con el peso en la parte delantera de los pies.",
            "Esperar con el tronco recto o echado atrás: el primer paso sale tarde.",
            "Grábate de lado en la espera y compara la inclinación de tu tronco con la suya.",
            ["Inclinación del tronco en la espera (vista lateral)"]),
         cp("stroke.return_ready_depth_m", "Dónde espera el saque (resto)", "m", 2, "m respecto a la línea de fondo cuando la rival saca (− = detrás)",
            "En el resto, colócate a la distancia de la línea a la que se coloca ella (más atrás en el primer saque, más adentro en el segundo).",
            "Restar siempre desde el mismo sitio, sea primer o segundo saque.",
            "Marca con un cono su sitio de resto y resta 10 saques desde ahí; luego un paso más adentro en los segundos.",
            ["Resto: posición de espera"]),
         cp("stroke.return_step_in_m", "Entra hacia la bola (resto)", "m", 2, "m que avanza hacia la red desde la espera hasta el contacto (− = retrocede)",
            "En el resto, entra hacia la bola como ella: el split step y el primer paso hacia delante te quitan tiempo de reacción a la rival.",
            "Retroceder en el resto: la bola te come y devuelves corto.",
            "Restos con una línea en el suelo 1 m delante: cruza la línea antes de golpear.",
            ["Resto: entrar hacia la bola"]),
         cp("class.ready_hands", "Manos en la espera", "", 0, "cómo sujeta la raqueta",
            "Coloca las manos como ella (arriba): si sujeta la garganta con la mano libre, gira hombros y raqueta juntos; si la separa, la mano libre ya apunta hacia la bola.",
            "Soltar o mover la mano libre sin intención: el giro se hace solo con el brazo.", "Espera con las manos como ella y gira hombros y raqueta juntos en el split step.",
            ["Giro de hombros (unit turn)"]),
     ]},
    {"id": "takeback", "title": "2 · Inicio de la preparación (giro de hombros)", "focus": "En cuanto veas que es derecha, gira hasta que la punta de la raqueta señale la valla lateral.", "when": "En cuanto sabe que es derecha: gira hombros y raqueta a la vez.",
     "checkpoints": [
         cp("stroke.takeback_vs_bounce", "Cuándo empieza a girar", "s", 2, "s respecto al bote de la bola (− = antes de que bote)",
            "Empieza a girar los hombros antes de que la bola bote en tu campo.",
            "Esperar al bote para preparar: llegas tarde y acortas el golpe.",
            "Peloteo suave: di «giro» cuando la bola cruce la red; tienes que estar de lado antes del bote.",
            ["Giro de hombros (unit turn)", "Adaptación a bola rápida, corta, alta, abierta"]),
         cp("stroke.takeback_vs_net", "Gira antes de que la bola cruce la red", "s", 2, "s respecto a cuando la bola cruza la red (− = antes de que la cruce)",
            "Empieza el giro de hombros en cuanto sepas que es derecha, con la bola aún en el campo de la rival o cruzando la red.",
            "Esperar a que la bola esté en tu campo para girar: todo lo demás llega tarde.",
            "Peloteo: di «giro» en voz alta cuando la bola cruce la red y comprueba que ya estás de lado; 3×10.",
            ["Giro de hombros (unit turn)"]),
         cp("stroke.dur_preparation", "Duración de la preparación", "s", 2, "s desde que empieza a girar hasta el armado completo",
            "Prepara con su ritmo: ni a trompicones ni tan lento que llegues tarde.",
            "Preparar de golpe en el último momento.",
            "Sombras con metrónomo: el giro y el armado en el tiempo de ella; luego peloteo.", []),
         cp("takeback.hands_apart", "Gira con la mano libre en la raqueta", "%", 0, "% de su altura entre las muñecas al empezar a girar (poco = la mano libre acompaña la raqueta)",
            "Empieza el giro con la mano libre en el cuello de la raqueta: hombros y raqueta giran juntos, como un bloque.",
            "Llevar la raqueta atrás solo con el brazo de la raqueta, con la mano libre suelta.",
            "Sombras: giro con las dos manos hasta que la punta señale la valla lateral; suelta la mano libre solo entonces; 3×10.",
            ["Giro de hombros (unit turn)"]),
         cp("takeback.shoulder_turn", "Giro de hombros al empezar", "°", 0, "° de giro (2D, desde detrás)",
            "Gira hombros y tronco como un bloque, con la raqueta delante del cuerpo.",
            "Llevar la raqueta atrás solo con el brazo.", "Sombras con la raqueta sujeta con las dos manos hasta que los hombros estén de lado.",
            ["Giro de hombros (unit turn)", "Rotación torácica"]),
         cp("stroke.takeback_vs_first_step", "Gira mientras se mueve", "s", 2, "s respecto a su primer paso (− = gira antes de dar el primer paso)",
            "Gira mientras corres hacia la bola, no al llegar.", "Correr de frente y girar al final.",
            "Bolas abiertas alternas: gira en el primer paso y corre ya de lado.", ["Pasos cruzados"]),
         cp("class.takeback", "Forma de la preparación", "", 0, "compacta / amplia / en bucle alto",
            "Prepara con la forma que usa ella (arriba: compacta, amplia o en bucle alto) y sin pararte: la raqueta no debe quedarse quieta atrás.",
            "Parar la raqueta atrás (punto muerto): pierdes la aceleración.",
            "Sombras dibujando una «gota» con la cabeza de la raqueta, sin pausas, a cámara lenta.", ["Bucle de la preparación (forma)"]),
     ]},
    {"id": "loaded", "title": "3 · Armado completo", "focus": "«Bote = armado»: cuando la bola bote, la raqueta ya está arriba y atrás.", "when": "Hombros girados al máximo, raqueta arriba y atrás, peso en la pierna de atrás.",
     "checkpoints": [
         cp("loaded.shoulder_turn", "Giro de hombros", "°", 0, "° (más = más de espaldas a la red)",
            "Hombros de lado, la espalda casi mirando a la red rival.", "Girar poco: el golpe sale solo de brazo.",
            "Con una pica a la espalda: gira hasta que señale el poste de la red.", ["Giro de hombros (unit turn)"]),
         cp("loaded.x_factor", "Separación hombros–cadera", "°", 0, "° que los hombros giran más que la cadera",
            "Los hombros giran más que la cadera: el tronco queda «enrollado» como un muelle.",
            "Girar cadera y hombros a la vez: no hay torsión que soltar.", "Sombras: gira hombros con la cadera quieta mirando al lateral.",
            ["Separación cadera–hombro (torque)", "Rotación pélvica"]),
         cp("loaded.elbow_non", "Brazo libre", "°", 0, "ángulo del codo libre (180 = estirado)",
            "El brazo libre casi estirado, paralelo a la línea de fondo y señalando la bola: mide la distancia.",
            "Brazo libre pegado al cuerpo: el giro se queda corto y pierdes la referencia de la bola.",
            "Lanza la bola con la mano libre y señálala con ese brazo hasta el bote; luego golpea.",
            ["Brazo libre paralelo a la línea de fondo en el giro; distancia a la bola"]),
         cp("loaded.com_over_feet", "Peso en la pierna de la raqueta al armar", "", 2, "dónde está su peso entre los pies (0 = sobre el pie del brazo de la raqueta, 1 = sobre el otro; menos de 0 = más allá)",
            "Al armar, carga el peso sobre la pierna del lado de la raqueta, como ella: es el muelle que empuja después.",
            "Armar con el peso en el otro pie o en los talones: no hay nada que empujar.",
            "Sombras: arma y nota el peso en la pierna del lado de la raqueta 1 s; luego golpea pasándolo al otro pie; 3×8.",
            ["Carga: flexión de rodillas"]),
         cp("loaded.racket_head_vs_wrist", "Cabeza de la raqueta respecto a la mano", "%", 0, "% de altura (+ por encima de la mano)",
            "La cabeza de la raqueta arriba, por encima de la mano, con la cara mirando al suelo.",
            "Raqueta baja desde el principio: el swing sale plano y sin aceleración.", "Sombras parando en el armado: comprueba en un espejo que la cabeza esté por encima de la mano.",
            ["Bucle de la preparación (forma)", "Cara de la raqueta en la caída y en el impacto"]),
         cp("loaded.elbow_dom_vs_shoulder", "Altura del codo en el armado", "%", 0, "% de altura respecto al hombro (+ por encima del hombro)",
            "Lleva el codo a la altura a la que lo lleva ella al armar.", "Cambiar la altura del codo de un golpe a otro (codo alto y codo bajo son dos estilos válidos: copia el suyo).",
            "Sombras parando en el armado frente a un espejo: el codo a su altura respecto al hombro.", []),
         cp("loaded.wrist_dom_vs_shoulder", "Mano en el armado", "%", 0, "% de altura respecto al hombro (+ por encima)",
            "Arriba, en el armado, lleva la mano a la altura del hombro a la que la lleva ella (no por encima de la cabeza).",
            "Mano muy alta (por encima de la cabeza): el armado se alarga y llegas tarde; muy baja: no hay bucle.",
            "Sombras parando en el armado frente a un espejo: la mano a la altura del hombro que marca su valor.",
            ["Bucle de la preparación (forma)"]),
         cp("loaded.elbow_dom", "Codo del brazo de la raqueta en el armado", "°", 0, "° del codo (180 = estirado)",
            "Arma con el codo doblado como ella y separado del cuerpo.",
            "Brazo estirado y rígido atrás, o el codo pegado al costado.",
            "Sombras parando en el armado: comprueba el ángulo del codo en un espejo.", []),
         # «Sin pausa arriba» (stroke.pause_at_loaded) is not a checkpoint: the still hand does not say whether the
         # racket stops (docs/validacion.md, 48 TV strokes); it is told in NOT_FROM_TV, the measure stays in the model
         cp("class.takeback_loop", "Forma del armado", "", 0, "bucle continuo / loop falso (para arriba) / recto atrás",
            "Copia la forma de ella: si hace un bucle continuo, que la raqueta suba y baje sin pararse arriba.",
            "Loop falso (subir y parar) o llevar la raqueta recta atrás y baja: sin bucle no hay aceleración.",
            "Sombras a cámara lenta dibujando su forma; después a velocidad normal sin pausas.",
            ["Bucle de la preparación (forma)"]),
         cp("loaded.elbow_dom_lateral", "Separación del codo en el armado", "%", 0, "% de altura hacia fuera del hombro",
            "Separa el codo del cuerpo como ella al armar.", "Codo pegado al costado: el brazo no tiene espacio para acelerar.",
            "Sombras con una pelota entre el codo y el costado sin apretarla.", []),
         cp("loaded.racket_tip_vs_head", "Punta de la raqueta respecto a su cabeza", "%", 0, "% de altura (+ la punta por encima de su cabeza)",
            "Copia la altura de la punta en el armado: si ella la tiene a la altura de la cabeza o por encima, la tuya igual.",
            "Punta muy por encima y mano alta: armado largo que llega tarde; punta caída desde el principio: no hay bucle.",
            "Sombras parando en el armado frente a un espejo lateral: la punta a la altura que marca su valor.",
            ["Bucle de la preparación (forma)"]),
         cp("loaded.racket_head_lateral", "Raqueta al lado del cuerpo o hacia la espalda", "%", 0, "% de altura respecto al hombro (+ al lado, − hacia la espalda)",
            "Mira si ella deja la raqueta al lado del cuerpo o la lleva hacia la espalda y copia su plano.",
            "Llevar la raqueta muy detrás de la espalda sin control: llegas tarde.",
            "Sombras frente a una pared lateral: la cabeza de la raqueta no debe tocarla.", []),
         cp("loaded.face_tilt", "Cuerdas al final del armado", "°", 0, "° de cierre de la cara (+ cuerdas hacia el suelo, − hacia el cielo)",
            "Lleva la cara de la raqueta como ella al final del armado (cerrada = mirando al suelo).",
            "Cara abierta hacia el cielo en el armado: tienes que corregirla en el swing y llegas tarde.",
            "Sombras parando en el armado: comprueba en un espejo hacia dónde miran las cuerdas.",
            ["Cara de la raqueta en la caída y en el impacto"]),
         cp("stroke.loaded_vs_bounce", "Armado completo respecto al bote", "s", 2, "s (≈ 0 = armada justo cuando bota la bola)",
            "Ten el armado completo cuando la bola bota.", "Seguir armando después del bote: prisa al final.",
            "Peloteo: di «bote» y comprueba que la raqueta ya está arriba y atrás.", ["Adaptación a bola rápida, corta, alta, abierta"]),
         cp("class.stance_loaded", "Apoyo al armar", "", 0, "abierto / semiabierto / neutro / cerrado",
            "Coloca el pie de atrás y carga el peso en él al armar.", "Armar con el peso en los talones.",
            "Sombras: armar, notar el peso en la pierna de atrás 1 s, golpear.", ["Apoyos abierto, semiabierto, neutro, cerrado"]),
         cp("practice.back_knee_loaded_deg", "Rodilla de atrás en la carga (vista lateral, entreno)", "°", 0, "° de la rodilla (180 = recta; 110-130 = carga profunda)",
            "Flexiona la rodilla de atrás como ella al armar.", "Armar con la pierna de atrás recta.",
            "Sombras con una silla detrás: rozarla con los glúteos al armar.",
            ["Rodilla de atrás en la carga (110–130°) y de delante en el impacto"]),
         cp("loaded.base_court_m", "Base al armar", "m", 2, "m entre los pies sobre la pista",
            "Abre la base como ella al armar: los pies a esa distancia te dan apoyo para girar y empujar.",
            "Pies juntos al armar: no hay base para empujar ni para girar.",
            "Marca su distancia con dos conos y arma con un pie en cada uno; 3×8 sombras.", ["Carga: flexión de rodillas"]),
         cp("loaded.back_foot_angle_deg", "Pie de atrás al armar", "°", 0,
            "° del pie de atrás (talón → dedo gordo) respecto a la línea de fondo: 0 = paralelo hacia el lado de la derecha, 90 = hacia la red",
            "Coloca el pie de atrás como ella al armar: de lado, más o menos paralelo a la línea de fondo, para cargar el peso encima y girar desde él.",
            "Armar con el pie de atrás apuntando a la red: la cadera ya está abierta y no queda giro que soltar.",
            "Sombras con una línea en el suelo: apoya el pie de atrás sobre ella con el ángulo de ella, arma y golpea; 3×8.",
            ["Apoyos abierto, semiabierto, neutro, cerrado"]),
         cp("loaded.hip_height", "Carga de piernas", "%", 0, "altura de la cadera, % de su altura (más bajo = más carga)",
            "Baja la cadera al armar: flexiona las rodillas para empujar después.", "Golpear con las piernas rectas.",
            "Sentadilla de un cuarto en el armado y empuje hacia arriba al golpear; 3×10.",
            ["Carga: flexión de rodillas", "Empuje de piernas / extensión triple (tobillo, rodilla, cadera)"]),
     ]},
    {"id": "acceleration", "title": "4 · Caída de la raqueta e inicio de la aceleración", "focus": "Deja caer la cabeza de la raqueta por debajo de la bola antes de ir hacia ella.", "when": "La raqueta cae detrás y por debajo antes de ir hacia delante; empieza a girar la cadera.",
     "checkpoints": [
         cp("stroke.wrist_drop", "Caída de la mano", "%", 0, "% de altura que baja la mano antes de acelerar",
            "Deja caer la raqueta por debajo de la altura a la que vas a golpear.", "Ir directo desde arriba: golpe plano hacia abajo.",
            "Golpea desde una caja: empieza con la raqueta por debajo de la bola y sube.",
            ["Caída de la raqueta por debajo de la mano", "Caída de la raqueta por debajo de la bola", "Fuerza en dirección incorrecta (horizontal o descendente)"]),
         cp("stroke.shoulders_open_first", "Abre primero la cadera", "s", 2, "s (+ = los hombros se abren antes que la cadera: apertura prematura)",
            "Empieza a girar la cadera y deja que los hombros la sigan.", "Abrir los hombros primero: pierdes la torsión (fuga de energía).",
            "Sombras: gira solo la cadera hacia la red manteniendo los hombros de lado 0,5 s; luego suelta.",
            ["Apertura prematura de hombros (fuga de energía)", "Separación cadera–hombro (torque)", "Rotación pélvica"]),
         cp("chain.proximal_to_distal", "Orden de la cadena: cadera → tronco → brazo", "", 0, "en qué % de golpes los picos de velocidad van en ese orden (con un fotograma de margen)",
            "Empieza el golpe desde abajo: piernas y cadera, después el tronco, y el brazo el último, como un látigo.",
            "Empezar con el brazo: el golpe sale sin cuerpo y cansa el hombro.",
            "Sombras a cámara lenta en tres tiempos («cadera, pecho, brazo»); luego seguido; 3×8.",
            ["Separación cadera–hombro (torque)", "Rotación pélvica"]),
         cp("stroke.weight_shift", "Transferencia de peso", "", 2, "cambio del peso entre los pies del armado al impacto (+ hacia el pie no dominante, el de delante en la derecha)",
            "Pasa el peso del pie de atrás al de delante mientras golpeas, como ella.",
            "Golpear con el peso atrás (cayendo hacia atrás): la bola sale sin peso.",
            "Sombras: armar con el peso atrás 1 s y golpear terminando apoyado en el pie de delante; 3×8.",
            ["Equilibrio al terminar"]),
         cp("stroke.acceleration_vs_bounce", "Empieza a acelerar respecto al bote", "s", 2, "s después del bote (ritmo con la bola: cae la raqueta mientras sube la bola)",
            "Deja caer la raqueta y empieza a acelerar cuando la bola sube tras botar, como ella.",
            "Acelerar antes del bote (llegas pronto y frenas) o muy tarde (golpe apurado).",
            "Peloteo diciendo «bote» y «ya»: «ya» es cuando empiezas a acelerar; ajusta el intervalo al suyo.",
            ["Adaptación a bola rápida, corta, alta, abierta"]),
         cp("stroke.hip_drop_cm", "Cuánto baja (espera → punto más bajo)", "cm", 0, "cm que baja la cadera desde la espera hasta su punto más bajo antes de golpear",
            "Baja la cadera tanto como ella antes de golpear: flexiona rodillas y cadera, no te agaches con la espalda.",
            "No bajar (piernas rectas) o bajar doblando la espalda.",
            "Frente a un espejo con una marca a la altura de tu cadera en la espera: baja hasta su medida y sube al golpear.",
            ["Carga: flexión de rodillas", "Empuje de piernas / extensión triple (tobillo, rodilla, cadera)"]),
         cp("stroke.hip_rise", "Empuje de piernas", "%", 1, "% de altura que sube la cadera hasta el impacto",
            "Empuja contra el suelo y sube la cadera mientras golpeas.", "Quedarse abajo: el golpe sale solo de brazo.",
            "Golpe desde rodillas flexionadas terminando de puntillas; 3×10.",
            ["Empuje de piernas / extensión triple (tobillo, rodilla, cadera)", "Reacción al suelo (fuerza contra la pista)"]),
         cp("acceleration.face_tilt", "Cuerdas en la caída", "°", 0, "° de cierre al empezar a acelerar (+ hacia el suelo)",
            "En la caída, cuerdas algo cerradas hacia el suelo, como ella.", "Abrir la cara al bajar la raqueta: la bola sale alta y sin efecto.",
            "Sombras lentas: para en la caída y mira las cuerdas.", ["Cara de la raqueta en la caída y en el impacto"]),
         cp("stroke.swing_low_to_high", "Trayectoria de abajo arriba", "°", 0, "° de subida de la mano en los 100 ms previos al impacto (2D desde detrás)",
            "Sube la raqueta de abajo arriba a través de la bola, más cuanto más efecto quieras.",
            "Swing horizontal o descendente: la bola se va a la red o sin efecto.",
            "Golpes por encima de una cuerda colocada 1 m sobre la red.",
            ["Trayectoria vertical del swing (de abajo arriba)", "Golpe plano, liftado o cortado", "Fuerza en dirección incorrecta (horizontal o descendente)"]),
         cp("practice.swing_angle_deg", "Ángulo real del swing (vista lateral, entreno)", "°", 0, "° medidos de lado en sus entrenamientos",
            "Busca ese mismo ángulo de subida en tus golpes.", "Swing plano por miedo a mandar la bola larga.",
            "Grábate de lado y compara el ángulo de subida de la mano en los últimos 0,1 s.",
            ["Ángulo real del swing de abajo arriba (+10° a +45°)"]),
         cp("stroke.racket_lag_deg", "Máximo retraso de la raqueta (lag)", "°", 0, "° más pequeño entre antebrazo y raqueta del armado al impacto (menos = más retraso)",
            "Deja que la raqueta se quede atrás mientras el brazo empieza a ir hacia delante, como ella: la muñeca relajada la retrasa sola.",
            "Muñeca rígida: la raqueta va a la vez que el brazo y no hay latigazo («casting» cuando se suelta pronto).",
            "Sombras lentas con la muñeca suelta: nota cómo la cabeza de la raqueta se queda atrás al empezar el swing.",
            ["Retraso de la muñeca (lag) y su liberación", "Liberación anticipada de la muñeca («casting»)"]),
         cp("acceleration.racket_forearm", "Retraso de la raqueta (lag)", "°", 0, "° entre antebrazo y raqueta (menos = más retraso)",
            "Deja que la raqueta se quede atrás de la mano al acelerar, con la muñeca relajada.",
            "Lanzar la raqueta con la muñeca desde atrás (casting).", "Golpes a media pista con la muñeca relajada, sintiendo que la mano tira de la raqueta.",
            ["Retraso de la muñeca (lag) y su liberación", "Liberación anticipada de la muñeca («casting»)"]),
         # 06-12 (#193, guía Ivanovic hueco 10): the free arm at the acceleration and the impact (fold, do not cross)
         cp("acceleration.elbow_non", "Brazo libre al empezar a acelerar", "°", 0, "° del codo del brazo libre (180° = estirado)",
            "Al empezar a acelerar, el brazo libre deja de señalar y empieza a plegarse hacia el cuerpo, tanto como el suyo.",
            "Dejar el brazo libre rígido y estirado mientras gira el tronco, o soltarlo hacia abajo antes de tiempo.",
            "Sombras: el brazo libre señala la bola en el armado y se dobla hacia el pecho al soltar la raqueta; 3×10.",
            ["Mano libre en la aceleración y el impacto: se pliega y no cruza"]),
     ]},
    {"id": "impact", "title": "5 · Impacto", "focus": "Golpea la bola delante y a tu distancia; mira el punto de impacto hasta después de golpear.", "when": "El contacto (sonido y bola).",
     "checkpoints": [
         cp("stroke.shoulder_brake", "Frenado de los hombros antes del contacto", "%", 0, "% que ha bajado la velocidad de giro de los hombros en el contacto (100 = parados)",
            "Gira el tronco fuerte y deja que se frene justo antes del contacto: esa energía pasa al brazo y a la raqueta.",
            "Seguir girando el tronco a tope en el contacto (todo es giro, el brazo va detrás) o frenar demasiado pronto.",
            "Sombras con la raqueta: gira y detén el pecho mirando a la red mientras el brazo sigue hacia delante; 3×8.", []),
         cp("impact.wrist_dom_vs_hip", "Altura del impacto", "%", 0, "% de altura respecto a la cadera (+ por encima)",
            "Golpea entre la cintura y el pecho; muévete para que la bola llegue ahí.", "Dejar que la bola te coma (demasiado alta) o golpear agachado sin flexionar.",
            "Peloteo marcando con conos dónde tienes que estar para que la bola llegue a la cintura.",
            ["Zona de impacto: altura y separación lateral"]),
         cp("impact.wrist_dom_lateral", "Separación lateral del cuerpo", "%", 0, "% de altura de la mano a la cadera",
            "Deja entre el cuerpo y la bola la distancia que deja ella (su número, arriba).", "Golpear pegado al cuerpo: el brazo se encoge.",
            "Pon una raqueta en el suelo marcando la distancia y golpea sin pisarla.", ["Zona de impacto: altura y separación lateral"]),
         cp("impact.wrist_non_lateral", "Mano libre en el impacto", "%", 0,
            "% de altura de la mano libre al centro de la cadera, de lado (+ hacia el lado de la raqueta, − hacia el suyo)",
            "En el contacto, la mano libre plegada cerca del cuerpo, donde la tiene ella: sin cruzar lejos a ningún lado.",
            "Que la mano libre se vaya lejos hacia atrás (el tronco se abre de más) o se quede cruzada delante (el tronco no gira).",
            "Sombras parando en el impacto frente a un espejo: la mano libre donde marca su valor («Cómo hacerlo tú»); 3×10.",
            ["Mano libre en la aceleración y el impacto: se pliega y no cruza"]),
         cp("impact.base_court_m", "Base en el impacto", "m", 2, "m entre los pies sobre la pista al golpear",
            "Golpea con los pies a la distancia a la que los tiene ella: base estable, ni junta ni exagerada.",
            "Golpear con los pies juntos o con un pie en el aire sin necesidad: pierdes equilibrio y precisión.",
            "Peloteo con dos marcas en el suelo a su distancia; golpea con un pie en cada una.", ["Equilibrio al terminar"]),
         cp("impact.front_foot_angle_deg", "Pie de delante en el impacto", "°", 0,
            "° del pie de delante (talón → dedo gordo) respecto a la línea de fondo: 0 = paralelo hacia el lado de la derecha, 90 = hacia la red, > 90 = cruzado",
            "Apoya el pie de delante apuntando hacia donde lo apunta ella: abierto hacia la red deja girar la cadera.",
            "Clavar el pie de delante de forma que la cadera no pueda girar (el apoyo cerrado es válido si la cadera gira).",
            "Peloteo con una marca en el suelo con su ángulo: pisa la marca con el pie de delante al golpear; 3×8.",
            ["Apoyos abierto, semiabierto, neutro, cerrado"]),
         cp("impact.back_foot_angle_deg", "Pie de atrás en el impacto", "°", 0,
            "° del pie de atrás respecto a la línea de fondo (0 = paralelo hacia el lado de la derecha, 90 = hacia la red)",
            "Deja que el pie de atrás gire hacia la red con la cadera al golpear, como ella.",
            "Pie de atrás clavado de lado en el impacto: frena el giro de la cadera.",
            "Sombras lentas mirando el pie de atrás: que la punta gire hacia la red al soltar la cadera; 3×8.",
            ["Rotación pélvica"]),
         cp("footwork.back_heel_lift", "Pivota sobre la punta del pie de atrás", "", 0,
            "en qué % de golpes levanta el talón de atrás con la punta apoyada (del armado a la terminación)",
            "Al soltar la cadera, levanta el talón de atrás y gira sobre la punta del pie, como ella: la punta se queda en el suelo.",
            "Golpear con el pie de atrás plano y clavado (la cadera no gira del todo) o levantar el pie entero.",
            "Sombras: arma, gira la cadera y termina con el talón de atrás levantado y los cordones mirando a la red; 3×10.",
            ["Rotación pélvica"]),
         cp("footwork.back_heel_lift_s", "Cuándo se levanta el talón de atrás", "s", 2,
            "s respecto al impacto en que el talón de atrás se despega del suelo (− = antes del impacto)",
            "Levanta el talón de atrás en el momento en que lo hace ella: cuando la cadera empieza a girar hacia la bola.",
            "Levantarlo muy pronto (pierdes el apoyo para empujar) o no levantarlo nunca.",
            "Sombras a cámara lenta: nota cuándo se despega el talón y hazlo coincidir con el giro de la cadera.",
            []),
         cp("class.back_at_impact", "Golpea retrocediendo", "", 0, "en qué % de golpes va hacia su línea de fondo al golpear",
            "Llega antes y golpea parada o avanzando: si tienes que retroceder, retrocede antes del bote y golpea ya apoyada.",
            "Golpear mientras retrocedes: el peso va hacia atrás y la bola sale corta y sin peso.",
            "Bolas profundas: retrocede rápido con pasos cruzados, para y golpea avanzando; 3×8.",
            ["Equilibrio al terminar"]),
         cp("stroke.feet_move_m", "Pies quietos al golpear", "m", 2, "m que más se mueve un pie del armado al impacto (0 = plantados)",
            "Fija los pies como ella del armado al impacto (si ella da un paso hacia la bola, dalo tú también).",
            "Seguir moviendo los pies mientras golpeas: el golpe sale sin base.",
            "Sombras: arma, quédate plantado y golpea; luego con un paso hacia la bola.", ["Equilibrio al terminar"]),
         cp("impact.elbow_dom", "Codo en el impacto", "°", 0, "° (180 = brazo recto; < 135 = doble flexión)",
            "Copia su brazo: mira si golpea con el brazo casi recto o con el codo flexionado y mantenlo igual en todos los golpes.",
            "Cambiar el brazo de un golpe a otro.", "Sombras parando en el impacto: comprueba el ángulo del codo en un espejo.",
            ["Extensión del codo", "Brazo recto o doble flexión"]),
         cp("stroke.head_motion_cm", "Cabeza quieta en el impacto", "cm", 1, "cm que se mueve la cabeza ±50 ms del contacto",
            "Mantén la cabeza quieta y mira el punto de impacto un instante después de golpear.",
            "Levantar la cabeza para ver adónde va la bola.", "Golpea y sigue mirando el punto de contacto hasta oír el bote en el otro campo.",
            ["Cabeza estable y eje vertical", "Mirada fija en el punto de impacto («quiet eye»)"]),
         cp("stroke.head_still_after_cm", "Cabeza quieta tras el impacto", "cm", 1,
            "cm que más se mueve la cabeza (centro de las orejas) respecto a los hombros en los 150 ms tras el contacto",
            "Después de golpear, deja la cabeza donde estaba un instante: el tronco gira y la cabeza lo acompaña sin levantarse a buscar la bola.",
            "Levantar o girar la cabeza en cuanto sale la bola: arrastra los hombros y el golpe se abre antes de tiempo.",
            "Golpea y di «uno» en voz alta mirando todavía el punto de impacto; solo entonces levanta la cabeza; 3×10.",
            ["Cabeza estable y eje vertical", "Mirada fija en el punto de impacto («quiet eye»)"]),
         cp("practice.contact_in_front_pct", "Impacto delante de la cadera (vista lateral, entreno)", "%", 0, "% de su altura por delante del centro de la cadera",
            "Golpea delante de la cadera de delante, nunca a la altura del cuerpo.", "Golpear tarde, con la bola a tu lado.",
            "Pon un cono delante del pie de delante y golpea la bola cuando pase a su altura.",
            ["Zona de impacto: delante de la cadera"]),
         cp("practice.trunk_lean_impact_deg", "Tronco hacia delante o atrás (vista lateral, entreno)", "°", 0, "° (+ hacia delante)",
            "Tronco erguido o algo hacia delante en el impacto.", "Echarse hacia atrás al golpear.",
            "Golpea terminando con el peso en el pie de delante.", ["Inclinación del tronco hacia delante o atrás en el impacto"]),
         # 06-12 (#196, guía Ivanovic, hueco 18): only the side view of her practice shows it
         cp("practice.elbow_in_front_impact_pct", "Codo por delante de la cadera (vista lateral, entreno)", "%", 0,
            "% de su altura del codo por delante del centro de la cadera en el impacto",
            "El codo llega por delante del cuerpo en el impacto, con el brazo empujando hacia la bola.",
            "Codo pegado o por detrás de la cadera: el golpe sale tarde y con el brazo.",
            "Sombras parando en el impacto: mira de lado en un espejo que el codo quede por delante de tu cadera.",
            ["Codo por delante de la cadera en el impacto (vista lateral)"]),
         cp("impact.trunk_tilt", "Inclinación del tronco", "°", 0, "° respecto a la vertical",
            "Tronco estable; inclínalo solo lo justo para subir la raqueta de abajo arriba.", "Doblarse hacia atrás o caerse hacia un lado.",
            "Sombras con una pica en la espalda: que no se separe de la columna.", ["Inclinación lateral del tronco"]),
         cp("impact.face_tilt", "Cara de la raqueta en el impacto", "°", 0, "° de cierre (estimación: la raqueta sale borrosa)",
            "Cara casi vertical, ligeramente cerrada.", "Cara abierta: la bola se va larga.",
            "Golpes lentos a media pista sintiendo la cara vertical en el contacto.", ["Cara de la raqueta en la caída y en el impacto"]),
         cp("class.ball_phase", "Bola subiendo, arriba o cayendo", "", 0, "en qué momento del bote golpea",
            "Si ella la toma subiendo, adelántate: no esperes a que la bola caiga.", "Retroceder siempre para esperar la bola.",
            "Golpes desde la línea de fondo sin retroceder, tomando la bola tras el bote.",
            ["Adaptación a bola rápida, corta, alta, abierta"]),
         cp("stroke.contact_vs_top", "Contacto respecto a lo más alto del bote", "s", 2, "s respecto al punto más alto de la bola tras botar (− = la toma subiendo)",
            "Golpea la bola en el momento del bote en que la golpea ella: si la toma en lo alto o subiendo, avanza hacia ella, no esperes a que baje.",
            "Retroceder siempre y golpear la bola cayendo: das tiempo a la rival y golpeas más bajo.",
            "Peloteo diciendo «arriba» cuando la bola llega a lo más alto tras botar: golpea en ese instante o justo antes; 3×10.",
            ["Adaptación a bola rápida, corta, alta, abierta"]),
     ]},
    {"id": "extension", "title": "6 · Extensión tras el impacto", "focus": "Lleva las cuerdas hacia tu objetivo, como si la bola siguiera pegada a ellas.", "when": "≈ 50 ms después del contacto: el brazo sigue hacia el objetivo.",
     "checkpoints": [
         cp("extension.arm_extension", "Extensión del brazo", "%", 0, "% del brazo extendido hacia delante",
            "Sigue empujando la raqueta hacia el objetivo después del contacto.", "Cortar el golpe en el impacto.",
            "Golpea y deja la raqueta apuntando al objetivo un segundo antes de terminar.", ["Extensión del codo"]),
         cp("stroke.swing_rise_after", "La raqueta sigue subiendo tras el impacto", "%", 0, "% de su altura que sube la mano en los 150 ms tras el impacto",
            "Atraviesa la bola: tras golpear, la raqueta sigue subiendo y hacia delante, como si la bola siguiera en las cuerdas.",
            "Frenar en el impacto: la bola sale sin efecto y corta.",
            "Golpea con un compañero que sujeta una raqueta 1 m delante de ti: tu raqueta pasa por encima de la suya; 3×8.", []),
         cp("extension.wrist_non_lateral", "Brazo libre recogido (catch)", "%", 0,
            "% de altura de la mano libre al centro de la cadera, de lado (+ hacia el lado de la raqueta, − hacia el suyo)",
            "Recoge el brazo libre hacia el pecho mientras giras: frena el lado del brazo libre y acelera la raqueta.",
            "Dejar el brazo libre suelto atrás o abajo.", "Sombras: al golpear, la mano libre «atrapa» la raqueta a la altura del pecho al terminar.",
            ["Brazo libre recogido al pecho tras el contacto («catch»)"]),
     ]},
    {"id": "finish", "title": "7 · Terminación", "focus": "Termina con la raqueta donde la termina ella (sobre el hombro contrario, o sobre el mismo si es un látigo).", "when": "La mano en su punto más alto.",
     "checkpoints": [
         cp("class.finish", "Tipo de terminación", "", 0, "sobre el hombro / limpiaparabrisas / látigo / alrededor del cuerpo",
            "Termina como ella en esa situación (en paralelos y bolas rápidas suele ser más corta).",
            "Terminar siempre igual sea cual sea la bola.", "Sombras de las tres terminaciones; luego peloteo cambiándolas a la voz del compañero.",
            ["Terminación sobre el hombro contrario", "Terminación en látigo sobre el mismo hombro (buggy whip)", "Terminación baja, a la cintura contraria"]),
         cp("finish.wrist_dom_vs_shoulder", "Terminación alta", "%", 0, "% de altura de la mano respecto al hombro al terminar (+ por encima)",
            "Termina con la mano a la altura a la que la termina ella: alta, a la altura del hombro o más.",
            "Terminar con la mano por debajo del pecho: el swing ha sido plano o se ha frenado.",
            "Golpea y quédate 2 s en la terminación: la mano a la altura de tu hombro o más, como ella.",
            ["Terminación sobre el hombro contrario"]),
         # 06-12 (#192, #216, guía Ivanovic hueco 9): «codo hacia la red y a la altura de la barbilla al terminar». Its
         # height is seen from behind; where it points (towards the net) is depth, not seen (NOT_FROM_TV)
         cp("finish.elbow_dom_vs_shoulder", "Codo al terminar", "%", 0, "% de altura del codo del brazo de la raqueta respecto al hombro al terminar (+ por encima)",
            "Termina con el codo del brazo de la raqueta a la altura a la que lo termina ella.",
            "Terminar con el codo caído junto al costado: el brazo se ha frenado en vez de acompañar el giro.",
            "Golpea y quédate 2 s en la terminación frente a un espejo: el codo respecto a tu hombro donde marca su valor («Cómo hacerlo tú»).",
            ["Codo al terminar: a la altura de la barbilla"]),
         cp("class.catch_racket", "La mano libre recoge la raqueta", "", 0, "en qué % de golpes las dos manos se juntan al terminar",
            "Al terminar, si ella lo hace, recoge la raqueta con la mano libre por el cuello: cierra el giro y te deja lista para la siguiente.",
            "Dejar el brazo libre suelto atrás al terminar.",
            "Sombras terminando con la mano libre agarrando el cuello de la raqueta junto al hombro; 3×10.", []),
         cp("finish.face_tilt", "Cuerdas al terminar", "°", 0, "° de cierre al final (+ hacia el suelo)",
            "Termina con la cara de la raqueta como ella (la cara gira y se cierra tras el contacto).",
            "Bloquear la muñeca y terminar con la cara abierta.", "Sombras: al terminar, mira dónde quedan las cuerdas.", []),
         cp("class.finish_trunk", "Hacia dónde mira el tronco al terminar", "", 0, "de frente a la red / girado hacia el lado del revés / mirando a la valla",
            "Termina con el tronco girado como ella en ese tipo de golpe (los cruzados y los golpes con más efecto suelen girar más).",
            "Dejar el tronco de lado al terminar (el brazo golpea solo) o pasarse del giro y perder el equilibrio.",
            "Sombras: termina y mira hacia dónde apunta tu pecho; compara con el suyo en el vídeo.",
            ["Terminación sobre el hombro contrario"]),
         cp("stroke.hip_rise_after_cm", "Cuánto sube tras golpear (punto más bajo → más alto)", "cm", 0, "cm que sube la cadera desde su punto más bajo hasta el más alto tras el impacto",
            "Empuja contra el suelo y sube como ella al golpear y terminar.",
            "Quedarse abajo al terminar: el golpe sale solo de brazo.",
            "Golpe desde la carga terminando de puntillas; mide con la marca del espejo cuánto subes.",
            ["Empuje de piernas / extensión triple (tobillo, rodilla, cadera)"]),
         cp("finish.base_court_m", "Base al terminar (en la pista)", "m", 2, "m entre los pies al terminar",
            "Termina con la base que tiene ella: estable para recuperar enseguida.", "Terminar con los pies juntos o desequilibrado.",
            "Golpea y quédate 2 s en la terminación con los pies marcados.", ["Equilibrio al terminar"]),
         cp("finish.head_over_base", "Equilibrio al terminar", "%", 0, "cabeza respecto al centro de los pies, % de altura",
            "Termina con la cabeza encima de los pies, sin caerte.", "Caerte hacia atrás o hacia un lado al terminar.",
            "Golpea y quédate quieto en la terminación 2 s; si te mueves, repite.", ["Equilibrio al terminar"]),
         cp("finish.base_width", "Base al terminar", "%", 0, "% de su altura entre tobillos al final",
            "Termina con los pies tan separados como ella: la base ancha sostiene el giro.",
            "Juntar los pies al terminar: pierdes el equilibrio y llegas tarde a la siguiente bola.",
            "Golpea y quédate en la terminación con los pies marcados en el suelo; compara con su anchura.", ["Equilibrio al terminar"]),
     ]},
    {"id": "recovery", "title": "8 · Recuperación", "focus": "Vuelve hacia el centro de tu zona antes de que tu bola cruce la red.", "when": "Primer paso de vuelta tras el golpe.",
     "checkpoints": [
         cp("footwork.recovery_start_s", "Cuándo empieza a recuperar", "s", 2, "s desde el impacto hasta el primer paso de vuelta",
            "Empieza a volver en cuanto terminas el golpe.", "Quedarte mirando la bola.",
            "Golpe + recuperación al centro con pasos laterales antes de que el compañero golpee.", ["Pasos de recuperación (laterales o cruzados)"]),
         cp("footwork.recovery_to_centre_m", "Vuelve hacia el centro", "m", 1, "m que se acerca al centro de la pista en el primer segundo tras golpear",
            "Tras golpear, vuelve hacia el centro de tu zona antes de que la bola llegue a la rival.",
            "Quedarte donde golpeaste mirando la bola.",
            "Golpe y vuelta: toca un cono en el centro antes de que el compañero golpee; 10 seguidas.",
            ["Pasos de recuperación (laterales o cruzados)"]),
         # 06-12 (#176, Uzu 2009): read in her next shot of the same point (its own phase 1), rally_links.split_again
         cp("footwork.split_again_vs_opp_s", "Nuevo split step", "s", 2,
            "s del aterrizaje del nuevo split step respecto al siguiente golpe de la rival (+ después), visto en su golpe siguiente del punto",
            "Tras recuperar, otro split step: cae justo cuando vuelve a golpear la rival.",
            "Seguir corriendo hacia el centro cuando la rival ya está golpeando.",
            "Golpe, recuperación y split step al «ya» del compañero cuando vuelve a golpear; 10 seguidas.",
            ["Nuevo split step antes del siguiente golpe de la rival"]),
         cp("class.recovery_first_step", "Primer paso de vuelta", "", 0, "lateral / cruzado / hacia delante…",
            "Si estás lejos del centro, primer paso cruzado; si estás cerca, pasos laterales.", "Volver de espaldas o andando.",
            "Desde una esquina: un cruce y dos laterales hasta el centro; 10 repeticiones.", ["Pasos de recuperación (laterales o cruzados)"]),
         cp("footwork.rear_leg_step_after", "La pierna de atrás pasa adelante", "", 0, "en qué % de golpes",
            "Deja que la pierna de atrás pase adelante tras el impacto: es el giro completo del cuerpo.", "Clavar los pies y frenar el giro.",
            "Sombras dejando que la pierna de atrás termine delante.", []),
     ]},
]

FEET = {"id": "feet", "title": "Pies: del split step al golpe", "focus": "Llega a la bola con pasos cortos al final, como si frenaras justo encima de una línea.", "when": "Todo el desplazamiento hacia la bola.",
        "checkpoints": [
         cp("footwork.crossover_steps", "Pasos cruzados", "", 0, "pasos cruzados en el golpe (hacia la bola y de vuelta)",
            "Cuando la bola te saca de sitio, cruza como ella: el pie de fuera pasa por delante y cubres más pista en menos pasos.",
            "Ir siempre con pasos laterales cortos a una bola lejana: llegas tarde.",
            "Desplazamientos de banda a banda: 2 pasos cruzados, apoyo y golpe en sombra; 3×6.",
            ["Pasos cruzados", "Pasos de recuperación (laterales o cruzados)"]),
            cp("footwork.first_step_s", "Primer paso tras el split step", "s", 2, "s desde el aterrizaje", "Primer paso explosivo hacia la bola nada más aterrizar.",
               "Dar un paso atrás antes de salir.", "Split step y primer paso a la orden de un compañero que señala un lado; 10 por lado.", ["Split step"]),
            cp("class.approach_main", "Tipo de pasos hacia la bola", "", 0, "cruzados / laterales / de carrera",
               "Lejos de la bola: pasos cruzados o de carrera; cerca: pasos laterales.", "Correr de frente y girar al final.",
               "Bolas alternas abiertas y cerradas; elige el paso según la distancia.", ["Pasos cruzados"]),
            cp("stroke.last_plant_vs_bounce", "Último apoyo respecto al bote", "s", 2, "s respecto al bote (− = el último pie llega antes de que bote la bola)",
               "Llega pronto: el último pie, firme en el suelo, cerca del momento en que bota la bola, como ella.",
               "Seguir corriendo cuando la bola ya ha botado: golpeas sin apoyo.",
               "Peloteo diciendo «bote»: en ese instante el último pie ya está apoyado; 3×10.", ["Pasos de ajuste"]),
            cp("stroke.loaded_vs_last_plant", "Arma respecto al último apoyo", "s", 2, "s (+ = termina de armar después de apoyar el último pie)",
               "Corre ya girada y termina el armado en los últimos pasos, como ella.",
               "Correr de frente y armar al llegar: todo llega tarde.",
               "Bolas abiertas: corre girada y termina de armar al poner el último pie; 3×8.", ["Pasos de ajuste"]),
            cp("footwork.adjustment_steps", "Pasos de ajuste", "", 0, "pasos cortos en los últimos 0,8 s",
               "Pequeños pasos al final para colocarte a la distancia justa.", "Llegar con un paso largo y golpear desequilibrado.",
               "Escalera de agilidad y después golpe; o pasos cortos alrededor de un cono antes de cada derecha.", ["Pasos de ajuste"]),
            cp("footwork.step_in", "Paso hacia dentro de la pista", "", 0, "en qué % de golpes da el paso de ataque",
               "En bolas cortas o lentas, entra en la pista con el pie de delante al golpear.", "Golpear las bolas cortas desde atrás.",
               "Bola corta: paso adelante con el pie no dominante y golpe; 3×8.", ["Paso de ataque hacia dentro de la pista (step-in)"]),
            cp("footwork.braking_step", "Paso de frenado", "", 0, "en qué % de golpes frena con un último paso largo",
               "En carrera, un último paso largo frena el cuerpo antes de golpear.", "Golpear corriendo sin frenar.",
               "Carrera lateral y frenado en un cono antes de golpear.", ["Apoyo abierto extremo defensivo"]),
            cp("footwork.drag_foot", "Pie de atrás que se arrastra", "", 0, "en qué % de golpes",
               "En bolas abiertas, deja que el pie de atrás se arrastre para mantener el equilibrio.", "Levantar el pie de atrás y perder el equilibrio.",
               "Bolas abiertas en carrera dejando que la puntera del pie de atrás roce el suelo.", ["Pie de arrastre (pie trasero que se arrastra)"]),
            cp("class.stance_impact", "Apoyo en el impacto", "", 0, "abierto / semiabierto / neutro / cerrado",
               "Usa el apoyo que ella usa en esa situación (ver condición elegida).", "Usar siempre el mismo apoyo.",
               "Peloteo cambiando de apoyo a la voz del compañero.", ["Apoyos abierto, semiabierto, neutro, cerrado", "Apoyo en suspensión (salto)"]),
            cp("footwork.path_m", "Recorrido hasta la bola", "m", 1, "metros desde el golpe de la rival", "Muévete pronto: cuanto antes salgas, menos corres al final.",
               "Salir tarde y llegar corriendo.", "Bolas a 3-4 m del centro: llega parado antes del bote.", []),
        ]}

# conditions the user combines (a stroke class each) with what changes and how to train it
CONDITIONS = {
    "shot_type": ("Dirección", {
        "cruzada": ("Cruzada: la más segura (más pista y la red más baja en el centro).", "Golpea la bola un poco antes del lado de tu cuerpo y termina hacia la esquina cruzada.", "Peloteo cruzado a una zona marcada; 20 seguidas."),
        "paralela": ("Paralela: menos pista y la red más alta; el contacto va algo más retrasado que en la cruzada y la cara, hacia la línea.", "Golpea un poco más tarde que en la cruzada respecto a tu cuerpo, con la cara hacia la línea y el apoyo más cerrado.", "Desde la esquina, 10 paralelas a un cono en la línea; luego alternando cruzada y paralela."),
        "al centro": ("Al centro: margen y profundidad para neutralizar.", "Golpe largo con margen sobre la red.", "Peloteo apuntando a la zona entre las líneas de servicio y fondo."),
        "invertida cruzada": ("Dentro-fuera: rodea la bola desde el lado del revés hacia la esquina cruzada de la rival.", "Rodea la bola con pasos laterales y abre la cadera hacia la esquina.", "Bolas al revés: rodea y golpea dentro-fuera; 3×8."),
        "invertida paralela": ("Dentro-dentro: desde el lado del revés hacia la línea paralela.", "Rodea la bola y golpea más tarde, con la cara hacia la línea.", "Bolas al revés alternando dentro-fuera y dentro-dentro."),
        "invertida al centro": ("Invertida al centro.", "Rodea la bola y busca profundidad.", "Bolas al revés al centro de la pista."),
    }),
    "stance_impact": ("Apoyo", {
        "abierto": ("Abierto: pies paralelos a la red; reacción rápida y mucho giro de cadera.", "Carga en la pierna de fuera y gira la cadera; útil en bolas rápidas y abiertas.", "Bolas abiertas golpeando con apoyo abierto y recuperación inmediata."),
        "semiabierto": ("Semiabierto: el equilibrio entre estabilidad y giro.", "Pie de fuera algo retrasado (45°), peso al de fuera y giro.", "Peloteo en semiabierto 20 bolas."),
        "neutro": ("Neutro: pie de delante hacia la red; transfiere el peso hacia delante.", "Da un paso con el pie no dominante hacia la bola.", "Bolas medias golpeando con paso adelante."),
        "cerrado": ("Cerrado: pie de delante cruzado; avanza el peso y da estabilidad a golpes planos y paralelos.", "Paso con el pie no dominante cruzando hacia la línea, peso hacia delante, tronco de lado más tiempo.", "Bolas paradas con apoyo cerrado a la línea paralela; 3×8."),
    }),
    "movement": ("Cómo llega", {
        "parada": ("Parada: tiempo para colocarse; el golpe más clásico.", "Llega antes y ajusta con pasos cortos; golpe completo.", "Bolas a la mano con colocación previa."),
        "en movimiento": ("En movimiento: ajusta mientras llega.", "Gira mientras te mueves; último paso de apoyo firme.", "Bolas a 2 m golpeando en movimiento."),
        "en carrera": ("En carrera: prioridad a llegar y frenar.", "Frena con el último paso y termina en látigo si vas justa.", "Bolas abiertas en carrera y recuperación."),
        "deslizando": ("Deslizando (tierra/hierba).", "Desliza sobre el pie de fuera mientras golpeas.", "Deslizamientos controlados en tierra."),
        "en el aire": ("En el aire: ataque a bolas altas o cortas.", "Salta desde el pie de atrás y golpea en el aire.", "Bolas altas golpeando con salto."),
    }),
    "swing": ("Efecto", {
        "plano": ("Plano: trayectoria recta, poco efecto; potencia.", "Swing más horizontal, contacto más adelantado.", "Golpes planos a una diana baja junto a la red."),
        "liftado (de abajo arriba)": ("Liftado: de abajo arriba; margen sobre la red y bote alto.", "Raqueta por debajo de la bola y subida marcada.", "Golpes por encima de una cuerda a 1 m sobre la red."),
        "cortado (de arriba abajo)": ("Cortado / defensivo: ganar tiempo o neutralizar.", "Cara algo abierta, swing de arriba abajo, corto.", "Bolas abiertas en carrera respondiendo con cortado profundo."),
    }),
    "court_side": ("Lado de la pista", {
        "lado de su derecha": ("Desde su lado derecho de la pista.", "Lo natural: derecha con el cuerpo de lado al lateral.", "Bolas a la zona derecha."),
        "centro": ("Desde el centro.", "Elige dirección con la cadera.", "Bolas al centro."),
        "lado de su revés": ("Desde el lado del revés (rodeando la bola).", "Rodea la bola con pasos laterales; derecha invertida.", "Bolas al revés para rodear."),
    }),
    "ball_height": ("Altura de la bola", {
        "rodilla": ("Bola baja (rodilla).", "Flexiona mucho las piernas, no te agaches con la espalda.", "Bolas bajas cortas golpeando con las rodillas flexionadas."),
        "cadera": ("A la cadera.", "Algo de flexión; swing de abajo arriba.", "Bolas a media altura."),
        "cintura-pecho": ("Cintura–pecho: la zona ideal.", "Colócate para que la bola llegue aquí.", "Peloteo buscando esta altura."),
        "pecho-hombro": ("Alta (pecho-hombro).", "Adelántate y tómala subiendo o retrocede para que baje.", "Bolas con mucho efecto alto."),
        "por encima del hombro": ("Muy alta.", "Tómala subiendo o salta; terminación alta.", "Bolas altas con salto."),
    }),
    "intent": ("Ataque o defensa", {
        "ataque": ("Ataque: bola cómoda (corta, lenta o media altura) para hacer daño.", "Entra en la pista, prepara completo y golpea hacia delante, a una esquina.", "Bolas cortas y lentas: entra y ataca a la esquina; 3×8."),
        "neutra": ("Neutra: mantener el peloteo con profundidad y margen.", "Golpe completo y profundo, con margen sobre la red.", "Peloteo profundo cruzado; 20 seguidas en los últimos 2 m."),
        "defensa": ("Defensa: llegar y devolver para recuperar la posición.", "Prioridad a llegar: armado corto, bola alta y profunda o cortada, y recuperar enseguida.", "Bolas muy abiertas o profundas: devuelve alto y al centro y vuelve; 3×8."),
    }),
    "width": ("Bola centrada o abierta", {
        "centrada": ("Bola centrada: le llega cerca, sin desplazamiento largo.", "Pasos de ajuste y golpe completo.", "Bolas a 1 m: dos pasos de ajuste y golpe."),
        "abierta": ("Bola abierta: tiene que desplazarse (1,2–2,6 m).", "Primer paso hacia la bola y gira mientras corres; último apoyo firme.", "Bolas a 2 m alternas: gira en el primer paso y golpea apoyada; 3×8."),
        "muy abierta": ("Bola muy abierta: carrera larga (más de 2,6 m).", "Paso cruzado, frena con el último apoyo y recupera enseguida.", "Bolas a banda: cruzado, frenado y golpe; recupera al centro; 3×6."),
    }),
    "ball_speed": ("Velocidad de la bola", {
        "lenta": ("Bola lenta: tienes que generar tú la potencia.", "Preparación completa, paso adelante y empuje de piernas.", "Bolas lentas atacando hacia dentro."),
        "media": ("Bola media.", "Golpe completo.", "Peloteo a ritmo medio."),
        "rápida": ("Bola rápida: prepara antes y acorta el armado.", "Giro temprano, armado compacto, usa la velocidad de la rival.", "Bolas rápidas desde cerca de la red del compañero."),
        "muy rápida": ("Bola muy rápida: casi un bloqueo.", "Giro de hombros mínimo y cara firme.", "Bolas muy rápidas bloqueando al centro."),
    }),
    "depth": ("Dónde golpea", {
        "dentro de la pista": ("Dentro de la pista: ataque.", "Paso hacia delante y golpe al subir.", "Bolas cortas atacando."),
        "sobre la línea": ("Sobre la línea de fondo.", "Posición estándar; tómala tras el bote sin retroceder.", "Peloteo sobre la línea."),
        "1-2 m detrás": ("1-2 m detrás de la línea.", "Más tiempo; golpe con más efecto para dar profundidad.", "Peloteo desde detrás."),
        "2-4 m detrás": ("Muy atrás: defensa.", "Más altura sobre la red para devolver profundo.", "Bolas profundas devolviendo alto."),
        "muy atrás": ("Muy lejos: defensa extrema.", "Bola alta y profunda para recuperar.", "Defensa desde el fondo."),
    }),
    "contact_type": ("Contacto", {
        "tras el bote": ("Tras el bote: la derecha normal.", "", ""),
        "media volea": ("Media volea (botepronto): justo al bote, muy baja.", "Flexiona mucho, armado muy corto y cara estable.", "Bolas a los pies golpeando al bote."),
        "volea": ("Volea de derecha: sin bote, junto a la red.", "Armado mínimo, muñeca firme y paso adelante.", "Voleas de derecha con paso adelante."),
        # no bounce behind the service line (situations.py): the ball followed, the hand not low
        "volea fuera de la línea de saque": ("Volea entre la línea de saque y el fondo: la bola no bota en su lado (la bola se siguió entera) y la toma de aire, lejos de la red.",
                                             "Paso adelante, armado corto y cara firme; la bola llega más baja y más lejos que junto a la red: empuja más largo.",
                                             "Desde detrás de la línea de saque, voleas de derecha profundas a la zona de fondo; 3×10."),
        "volea de fondo a media pista": ("Volea a media pista con el golpe de fondo: sin bote, entre la línea de saque y el fondo, con la preparación amplia y la terminación completa de su derecha (la empuñadura no se ve en la tele: se reconoce por el swing).",
                                         "Entra hacia la bola alta y lenta, prepara como en la derecha de fondo y tómala de aire antes de que baje; termina completa.",
                                         "Bolas altas y lentas a media pista: entra y golpéalas sin bote con la derecha completa a una esquina; 3×8."),
    }),
    # the situations the user named (situations.py): her ball crossing short near the sideline, and a short
    # ball taken near the net by its height
    "shot_angle": ("Golpe angulado", {
        "angulado": ("Angulado: bola cruzada que bota corta (antes de la línea de saque de la rival) y a menos de 1,4 m de su lateral; saca a la rival de la pista.",
                     "Golpea la bola un poco antes y más por delante que en la cruzada profunda, con más subida de abajo arriba; la cara mira hacia el lateral.",
                     "Desde una esquina o el centro, cruzadas cortas a un cono junto al lateral, delante de la línea de saque; 3×8."),
        "no angulado": ("Sin ángulo: el resto de sus golpes con el bote medido (profundos, al centro o paralelos).",
                        "Golpe completo hacia la profundidad.", "Peloteo cruzado profundo; 20 seguidas detrás de la línea de saque."),
    }),
    # 06-12 (#209, #210): her own ball by its flight (situations.shot_kind): a lob flies ≥ 2 s, a drop shot dies near the net
    "shot_kind": ("Golpe especial", {
        "globo": ("Globo: su bola vuela 2 s o más hasta botar (sube unos 5 m): para defenderse o pasar a la rival que sube a la red.",
                  "Cara algo abierta, golpe de abajo arriba largo y lento, terminación alta; apunta 2-3 m dentro de la línea de fondo rival.",
                  "Desde el fondo, globos por encima de una compañera en la red a la zona del fondo; 3×8."),
        "dejada": ("Dejada: su bola bota a menos de 3 m de la red y lenta (≤ 50 km/h): para sorprender a la rival lejos de la red.",
                   "El mismo armado que su derecha normal para no avisar; cara abierta, golpe corto que frena la bola; poca terminación.",
                   "Desde la línea de fondo, dejadas a una zona de 3 m junto a la red con el armado de siempre; 3×8."),
    }),
    "net_ball": ("Bola corta cerca de la red", {
        "corta baja cerca de la red": ("Bola corta y baja: la toma tras el bote con los pies a menos de 1 m detrás de la línea de saque (o más cerca de la red) y la mano a la altura de la rodilla.",
                                       "Corre pronto, baja con las piernas (no con la espalda), armado corto y golpe de abajo arriba para pasar la red; recupera hacia la red o hacia atrás.",
                                       "Bolas cortas y bajas (dejadas): corre, flexiona y levanta la bola con armado corto a una esquina; 3×8."),
        "corta a media altura cerca de la red": ("Bola corta a media altura cerca de la red: la ocasión de atacar.",
                                                 "Llega antes de que baje, paso adelante y golpe hacia una esquina; sigue hacia la red.",
                                                 "Bolas cortas a la cadera: entra, ataca a la esquina y sube a la red; 3×8."),
        "corta alta cerca de la red": ("Bola corta y alta cerca de la red: para cerrar el punto.",
                                       "Llega pronto, armado alto y golpe plano hacia abajo y adelante, al hueco o en ángulo.",
                                       "Bolas cortas y altas: entra y golpea plano a la esquina abierta; 3×8."),
    }),
    # the return of serve and its variants (returns.py): only her returns have these classes
    "play": ("Momento del punto", {
        "resto": ("Resto: la bola más rápida y con menos tiempo del punto; prima devolverla profunda y al centro antes que ganar el punto.", "Split step cuando la rival golpea el saque, giro de hombros inmediato y armado corto; usa la velocidad del saque.", "Restos a un compañero que saca desde la línea de servicio (más rápido de lo normal), devolviendo al centro; 3×10."),
        "inicio del punto": ("Inicio del punto (su 1.º o 2.º golpe, tras su saque o el resto): el primer golpe que abre o neutraliza el punto.", "Colócate pronto tras el saque o el resto y busca un golpe profundo o la primera bola de ataque.", "Saque + derecha: saca y ataca la primera bola con la derecha; 3×8."),
        "peloteo": ("Peloteo: golpes de fondo dentro del punto, con más tiempo y elección de dirección.", "Recupera, split step y golpe completo; cambia de dirección con margen.", "Peloteo cruzado 10 golpes y cambio a la paralela."),
    }),
    "serve_number": ("Saque que resta", {
        "primer saque": ("Resto de primer saque: bola más rápida y plana; el objetivo es meterla profunda.", "Espera más atrás, armado mínimo (casi un bloqueo) y cara firme hacia el centro.", "Restos de primeros saques fuertes bloqueando al centro, profundo; 3×10."),
        "segundo saque": ("Resto de segundo saque: bola más lenta y con más efecto; la ocasión de atacar.", "Espera más adentro, entra hacia la bola y haz el swing completo hacia una esquina.", "Segundos saques con efecto: entra y ataca a la esquina; 3×10."),
    }),
    # the kind of return (returns.return_type): from her preparation, finish and swing path, with the
    # boundaries those classes already have; only her near-side forehand returns carry it
    "return_type": ("Tipo de resto", {
        "bloqueo": ("Resto bloqueado: preparación compacta y terminación corta, delante del cuerpo; aprovecha la velocidad del saque.", "Gira los hombros con la raqueta delante, cara firme y empuja hacia el centro con una terminación corta hacia el objetivo.", "Primeros saques fuertes desde la línea de servicio: bloquea al centro, profundo, sin swing; 3×10."),
        "armado corto": ("Armado corto y terminación completa: prepara poco por falta de tiempo, pero no frena el brazo.", "Armado compacto y swing hasta el final: termina sobre el hombro o alrededor del cuerpo.", "Restos de saques medios: armado de media raqueta y terminación completa; 3×10."),
        "swing completo": ("Resto con swing completo: el resto agresivo, cuando el saque deja tiempo (más lento o de segundo saque).", "Entra hacia la bola, prepara completo y golpea hacia una esquina.", "Segundos saques con efecto: entra y ataca con swing completo a una esquina; 3×10."),
        "cortado": ("Resto cortado: la mano va de arriba abajo antes del contacto (trayectoria medida, no el efecto); para ganar tiempo con saques muy rápidos, abiertos o bajos.", "Cara algo abierta y swing corto de arriba abajo; busca profundidad y recupera.", "Saques abiertos y rápidos: resta cortado y profundo al centro; 3×8."),
    }),
    "serve_dir": ("Dirección del saque", {
        "abierto": ("Saque abierto: te saca de la pista; hay que llegar y recuperar.", "Primer paso diagonal hacia la bola (cruzado si va muy abierto), armado corto y recuperación inmediata hacia el centro.", "Saques abiertos: resta cruzado y vuelve al centro en 3 pasos."),
        "al cuerpo": ("Saque al cuerpo: te quita espacio para el brazo.", "Aparta el cuerpo con un paso lateral hacia el lado contrario a la derecha para dejar sitio al brazo.", "Saques al cuerpo: paso de apertura y resto al centro; 3×8."),
        "a la T": ("Saque a la T: por el centro; poco ángulo para el resto.", "Paso hacia el centro y giro rápido; resta profundo al centro o cruzado.", "Saques a la T: resto profundo al centro; 3×8."),
    }),
    "return_side": ("Lado del resto", {
        "iguales": ("Resto desde el lado de iguales (derecha del que resta).", "En la derecha, la bola abierta te lleva fuera de la pista: recupera hacia el centro tras restar.", "Restos en iguales alternando saque abierto y a la T."),
        "ventaja": ("Resto desde el lado de ventaja.", "La derecha recibe sobre todo saques a la T o al cuerpo: prepara el paso de apertura.", "Restos en ventaja con saques a la T y al cuerpo."),
    }),
}
RELAX_ORDER = ["intent", "width", "serve_dir", "return_side", "serve_number", "return_type", "depth", "ball_speed", "ball_height", "court_side", "net_ball", "shot_kind", "contact_type", "swing", "movement", "stance_impact", "shot_angle", "shot_type", "play"]

# items of the user's matrix that TV cannot measure, with what to do about them anyway
NOT_FROM_TV = [
    ("Reacción al suelo, tasa de desarrollo de fuerza", "Se nota en el empuje de piernas (fase 4, medido)."),
    ("Pronación del antebrazo, flexión palmar, desviación de la muñeca", "Deja la muñeca relajada; la pronación sale sola tras el contacto si el brazo está suelto."),
    ("Mirada fija en el impacto (quiet eye)", "Ver «Cabeza quieta en el impacto» (fase 5)."),
    # 06-12 (#189): the coaches' «how» of phase 1 (Olivari); the gaze is not seen from behind
    ("Hacia dónde mira en la espera (la raqueta de la rival)",
     "Consejo de entrenador: en la espera, mira la raqueta de la rival, no la bola; su golpe es la señal para caer del split step "
     "(fase 1, eso sí se mide)."),
    ("Estabilidad lumbopélvica, activación de oblicuos, electromiografía", "Trabajo de core fuera de pista; en el golpe, «abre primero la cadera» (fase 4)."),
    ("Trayectoria de dentro a fuera (horizontal)", "Ver la dirección «invertida cruzada» (dentro-fuera)."),
    ("Relajación y tensión de la empuñadura", "Agarre suave (3 de 10) en la preparación y firme solo en el contacto."),
    # 06-12 (#192, #216): the guide's «hacia adelante» finish and the elbow pointing at the net are directions towards the net
    ("Terminación «hacia adelante» (hacia el objetivo) y codo apuntando a la red al terminar",
     "Es la dirección hacia la red, la de la cámara: no se ve desde detrás. Ver «Extensión del brazo» (fase 6), «Terminación alta» y «Codo al terminar» (fase 7)."),
    ("Propiedades de la raqueta (swingweight, rigidez, encordado, tensión)", "Fuera del vídeo; elige una raqueta que puedas acelerar sin forzar el brazo."),
    ("Velocidad de la cabeza en km/h, velocidad angular en °/s, efecto en rpm, velocidad de salida", "Solo comparaciones entre sus golpes (velocidad relativa de la raqueta)."),
    ("Rangos articulares y cargas del codo", "Si te duele el codo, revisa el agarre y no golpees tarde."),
    ("Aerodinámica, altitud, temperatura, humedad", "En altitud o con calor la bola vuela más: más efecto."),
    ("Empuñadura exacta (bisel) en la espera y al golpear, y el cambio de empuñadura", "La mano ocupa 20-40 px en la tele: no se ve. En «Su patrón típico» se dice con qué empuñaduras son compatibles sus medidas (estimación); usa la que te deje golpear a su altura y distancia."),
    ("Altura del split step", "Se mide cuándo cae (fase 1), no cuánto salta: basta un salto pequeño, de unos centímetros."),
    ("Momento de los picos de la cadena cinética en milisegundos", "Se mide el orden (cadera → tronco → brazo), no los ms: a 25-50 fps el error es de un fotograma."),
    ("Pausa arriba: si la raqueta se para al final del armado", "No medible desde la tele (validación con 48 golpes de TV: "
     "la mano quieta no dice si la raqueta se para; con el bucle la cabeza sigue girando alrededor de una mano casi quieta). "
     "Del armado al swing sin pararte arriba: di «gira, atrás, golpe» sin silencio entre «atrás» y «golpe». "
     "Lo quieta que está su mano sigue en «Su patrón típico», solo como dato."),
    ("Velocidad y efecto del saque que resta (km/h, rpm)", "Se ve indirectamente en el tiempo que tiene desde el saque (velocidad de la bola, condición «Velocidad de la bola») y en si es primer o segundo saque."),
]


def learn_keys() -> list[str]:
    return [c["key"] for ph in PHASES + [FEET] for c in ph["checkpoints"]]


# focus of attention for each phase: the effect on the racket or the ball, not the joint (Wulf: an
# external focus learns faster), one per phase so that one session works on one thing

# «Tu plan»: what to copy first, in the order coaches build a forehand (ITF, Tennis Australia): time
# first (without time nothing else comes out), then the contact (distance and base), then the legs,
# then the swing path, then the finish. The screen takes the first 3 themes that have a reliable value
# of hers in the chosen strokes.
PLAN = [
    ("tiempo", "stroke.loaded_vs_bounce", "Prepárate a tiempo", "Sin tiempo no sale nada de lo demás: es lo primero que corrigen los entrenadores."),
    ("tiempo", "stroke.takeback_vs_bounce", "Empieza a preparar antes", "Empezar a girar pronto da tiempo a todo lo demás."),
    ("contacto", "impact.wrist_dom_lateral", "Golpea a su distancia de la bola", "La distancia al impacto decide si puedes soltar el brazo o vas encogido."),
    ("contacto", "impact.base_court_m", "Golpea con su base", "Una base estable en el impacto da control y potencia."),
    ("piernas", "stroke.hip_drop_cm", "Baja y sube como ella", "Las piernas empiezan la cadena: sin carga el golpe sale solo de brazo."),
    ("trayectoria", "stroke.swing_low_to_high", "Swing de abajo arriba", "La trayectoria decide la altura y el efecto de la bola."),
    ("terminacion", "class.finish", "Termina como ella", "Una terminación completa es la señal de que no has frenado el brazo."),
]


# «Cómo hacerlo tú» with her number (none for the face while accelerating and at contact: the racket is
# blurred there, an estimate is never a number to copy): the cue written with her median in the chosen strokes, only when
# her value can be trusted (never noise or bias). {v} = her value without sign (cm and m scaled to the
# user's height when given); {h} = a share of height said as the user's own («un 12 % de tu altura,
# ≈ 21 cm»). A pair is (value ≥ 0, value < 0) for measures with a sign.
TARGETS = {
    "footwork.split_landing_vs_opp_s": ("Aterriza del split step {v} después del golpe de la rival, como ella.", "Aterriza del split step {v} antes del golpe de la rival, como ella."),
    "ready.hip_height": "Espera con la cadera a un {h} del suelo, como ella.",
    "ready.base_width": "Espera con los tobillos separados un {h}, como ella.",
    "stroke.takeback_vs_bounce": ("Empieza a girar los hombros como mucho {v} después del bote, como ella.", "Empieza a girar los hombros {v} antes de que bote la bola, como ella."),
    "stroke.takeback_vs_net": ("Empieza a girar como mucho {v} después de que la bola cruce la red, como ella.", "Empieza a girar {v} antes de que la bola cruce la red, como ella."),
    "stroke.last_plant_vs_bounce": ("Apoya el último pie {v} después del bote, como ella.", "Apoya el último pie {v} antes de que bote la bola, como ella."),
    "stroke.loaded_vs_last_plant": ("Termina de armar {v} después de apoyar el último pie, como ella.", "Termina de armar {v} antes de apoyar el último pie, como ella."),
    "stroke.dur_preparation": "Del inicio del giro al armado completo, unos {v}, como ella.",
    "loaded.wrist_dom_vs_shoulder": ("Arma con la mano un {h} por encima del hombro, como ella.", "Arma con la mano un {h} por debajo del hombro, como ella."),
    "loaded.elbow_dom": "Arma con el codo a unos {v} (180° = estirado), como ella.",
    "stroke.contact_vs_top": ("Golpea {v} después de que la bola llegue a lo más alto, como ella.", "Golpea {v} antes de que la bola llegue a lo más alto (subiendo), como ella."),
    "finish.wrist_dom_vs_shoulder": ("Termina con la mano un {h} por encima del hombro, como ella.", "Termina con la mano un {h} por debajo del hombro, como ella."),
    "finish.elbow_dom_vs_shoulder": ("Termina con el codo un {h} por encima del hombro, como ella.", "Termina con el codo un {h} por debajo del hombro, como ella."),
    "takeback.shoulder_turn": "Al empezar la preparación, gira los hombros unos {v}, como ella.",
    "stroke.takeback_vs_first_step": ("Empieza a girar {v} después de tu primer paso, como ella.", "Empieza a girar {v} antes de tu primer paso, como ella."),
    "loaded.shoulder_turn": "En el armado, gira los hombros unos {v}, como ella.",
    "loaded.x_factor": ("En el armado, que los hombros giren unos {v} más que la cadera, como ella.", "Desde detrás, en 2D, su cadera parece girar más que los hombros: no es fiable; copia el giro de hombros."),
    "loaded.elbow_non": "Brazo libre con el codo a unos {v} (180° = estirado), como ella.",
    "loaded.racket_head_vs_wrist": ("Arma con la cabeza de la raqueta un {h} por encima de la mano, como ella.", "Arma con la cabeza de la raqueta un {h} por debajo de la mano, como ella."),
    "loaded.elbow_dom_vs_shoulder": ("Arma con el codo un {h} por encima del hombro, como ella.", "Arma con el codo un {h} por debajo del hombro, como ella."),
    "loaded.elbow_dom_lateral": "Arma con el codo separado un {h} hacia fuera del hombro, como ella.",
    "loaded.racket_tip_vs_head": ("Arma con la punta de la raqueta un {h} por encima de tu cabeza, como ella.", "Arma con la punta de la raqueta un {h} por debajo de tu cabeza, como ella."),
    "loaded.racket_head_lateral": ("Arma con la raqueta al lado del cuerpo, un {h} hacia fuera del hombro, como ella.", "Arma con la raqueta hacia la espalda, un {h} detrás del hombro, como ella."),
    "loaded.face_tilt": ("Al final del armado, cuerdas cerradas unos {v} hacia el suelo, como ella.", "Al final del armado, cuerdas abiertas unos {v} hacia el cielo, como ella."),
    "stroke.loaded_vs_bounce": ("Ten el armado completo como mucho {v} después del bote, como ella.", "Ten el armado completo {v} antes de que bote la bola, como ella."),
    "loaded.base_court_m": "Arma con los pies a {v} el uno del otro, como ella.",
    "loaded.hip_height": "Arma con la cadera a un {h} del suelo, como ella.",
    "stroke.wrist_drop": "Antes de acelerar, deja caer la mano un {h}, como ella.",
    "stroke.shoulders_open_first": ("Ella abre los hombros {v} antes que la cadera: si te pasa, empieza por la cadera.", "Empieza a girar la cadera {v} antes que los hombros, como ella."),
    "stroke.acceleration_vs_bounce": ("Empieza a acelerar {v} después del bote, como ella.", "Empieza a acelerar {v} antes del bote, como ella."),
    "stroke.hip_drop_cm": "Baja la cadera {v} desde la espera hasta el punto más bajo, como ella.",
    "stroke.hip_rise": ("Sube la cadera un {h} hasta el impacto, como ella.", "Ella aún baja un {h} hasta el impacto: no te levantes antes de golpear."),
    "stroke.swing_low_to_high": ("Sube la mano unos {v} en el último tramo antes del impacto, como ella.", "Ella baja la mano unos {v} antes del impacto (golpe plano o cortado): es su golpe de esta situación."),
    "stroke.racket_lag_deg": "Deja que la raqueta se retrase hasta unos {v} con el antebrazo, como ella.",
    "acceleration.racket_forearm": "Al empezar a acelerar, raqueta a unos {v} del antebrazo, como ella.",
    "stroke.shoulder_brake": "Frena el giro de los hombros un {v} al llegar al contacto, como ella.",
    "impact.wrist_dom_vs_hip": ("Golpea con la mano un {h} por encima de la cadera, como ella.", "Golpea con la mano un {h} por debajo de la cadera, como ella."),
    "impact.wrist_dom_lateral": "Golpea con la mano separada un {h} de la cadera, como ella.",
    "acceleration.elbow_non": "Al empezar a acelerar, el codo del brazo libre a unos {v} (180° = estirado), como ella.",
    "impact.wrist_non_lateral": ("En el impacto, la mano libre un {h} hacia el lado de la raqueta respecto a la cadera, como ella.",
                                 "En el impacto, la mano libre un {h} hacia su lado respecto a la cadera, como ella."),
    "impact.base_court_m": "Golpea con los pies a {v} el uno del otro, como ella.",
    "loaded.back_foot_angle_deg": ("Al armar, pie de atrás a unos {v} de la línea de fondo (0° = paralelo, 90° = hacia la red), como ella.",
                                   "Al armar, pie de atrás con la punta {v} hacia atrás respecto a la línea de fondo, como ella."),
    "impact.front_foot_angle_deg": ("En el impacto, pie de delante a unos {v} de la línea de fondo (90° = hacia la red), como ella.",
                                    "En el impacto, pie de delante con la punta {v} hacia atrás respecto a la línea de fondo, como ella."),
    "impact.back_foot_angle_deg": ("En el impacto, pie de atrás a unos {v} de la línea de fondo (90° = hacia la red), como ella.",
                                   "En el impacto, pie de atrás con la punta {v} hacia atrás respecto a la línea de fondo, como ella."),
    "footwork.back_heel_lift_s": ("Levanta el talón de atrás {v} después del impacto, como ella.",
                                  "Levanta el talón de atrás {v} antes del impacto, como ella."),
    "stroke.feet_move_m": "Del armado al impacto, que los pies no se muevan más de {v}, como ella.",
    "impact.elbow_dom": "Golpea con el codo a unos {v} (180° = recto), como ella.",
    "stroke.head_motion_cm": "Que la cabeza no se mueva más de {v} al golpear, como ella.",
    "stroke.head_still_after_cm": "Tras golpear, que la cabeza no se mueva más de {v} respecto a los hombros, como ella.",
    "impact.trunk_tilt": "Tronco inclinado unos {v} respecto a la vertical al golpear, como ella.",
    "extension.arm_extension": "Tras el impacto, estira el brazo un {v} hacia delante, como ella.",
    # 06-12: the measure is sideways (+ towards the racket's side), not a height: it said «por encima de la cadera»
    "extension.wrist_non_lateral": ("Recoge la mano libre a un {h} hacia el lado de la raqueta respecto a la cadera, como ella.",
                                    "Recoge la mano libre a un {h} hacia su lado respecto a la cadera, como ella."),
    "finish.face_tilt": ("Termina con las cuerdas cerradas unos {v} hacia el suelo, como ella.", "Termina con las cuerdas abiertas unos {v} hacia el cielo, como ella."),
    "stroke.hip_rise_after_cm": "Sube la cadera {v} desde su punto más bajo hasta terminar, como ella.",
    "finish.base_court_m": "Termina con los pies a {v} el uno del otro, como ella.",
    "finish.head_over_base": "Termina con la cabeza a menos de un {h} del centro de los pies, como ella.",
    "finish.base_width": "Termina con los tobillos separados un {h}, como ella.",
    "footwork.recovery_start_s": "Da el primer paso de vuelta {v} después de golpear, como ella.",
    "footwork.split_again_vs_opp_s": ("Tras recuperar, cae del nuevo split step {v} después del siguiente golpe de la rival, como ella.",
                                      "Tras recuperar, cae del nuevo split step {v} antes del siguiente golpe de la rival, como ella."),
    "stroke.return_ready_depth_m": ("En el resto, espera {v} por delante de la línea de fondo, como ella.", "En el resto, espera {v} detrás de la línea de fondo, como ella."),
    "stroke.return_step_in_m": ("En el resto, entra {v} hacia la bola desde la espera, como ella.", "En el resto, ella retrocede {v} desde la espera: con saques muy rápidos, gana tiempo así."),
}

# words of the screen a person may not know, with what they mean (shown as a glossary and as a hint
# on the word)
GLOSSARY = [
    ("resto", "Golpe que devuelve el saque de la rival: su primer golpe del punto cuando saca la otra."),
    ("lado de iguales", "Mitad derecha de la pista (vista desde quien resta): se resta ahí cuando se han jugado 0, 2, 4… puntos del juego."),
    ("lado de ventaja", "Mitad izquierda (vista desde quien resta): se resta ahí con 1, 3, 5… puntos jugados."),
    ("saque a la T", "Saque que bota junto a la línea central, la «T» que forman la línea central y la de saque."),
    ("saque abierto", "Saque que bota cerca de la línea lateral y saca a quien resta de la pista."),
    ("saque al cuerpo", "Saque dirigido a quien resta, al centro de su cuadro: le quita espacio para el brazo."),
    ("resto bloqueado", "Resto con preparación compacta y terminación corta, delante del cuerpo: se usa la velocidad del saque (también «bloqueo»)."),
    ("split step", "Pequeño salto con los dos pies justo cuando golpea la rival; al aterrizar sales hacia la bola."),
    ("armado", "Final de la preparación: hombros girados al máximo y raqueta arriba y atrás, lista para bajar."),
    ("preparación", "Desde que sabes que es derecha hasta el armado: giro de hombros y raqueta atrás."),
    ("caída de la raqueta", "La raqueta baja por detrás y por debajo de la bola antes de ir hacia delante."),
    ("aceleración", "Desde la caída hasta el impacto: la raqueta gana velocidad."),
    ("impacto", "El instante en que la raqueta toca la bola (también «contacto»)."),
    ("extensión", "Justo después del impacto: el brazo sigue hacia delante, hacia donde va la bola."),
    ("terminación", "Final del golpe: dónde acaban la raqueta y el brazo (sobre el hombro, limpiaparabrisas…)."),
    ("recuperación", "Volver a colocarse para el siguiente golpe tras golpear."),
    ("apoyo abierto", "Pies en paralelo a la red al golpear: se carga y gira sobre la pierna exterior (la del brazo de la raqueta)."),
    ("apoyo cerrado", "El pie de delante cruza hacia el lado de la derecha: el cuerpo queda de lado."),
    ("apoyo semiabierto", "Entre abierto y neutro: el pie de delante algo adelantado."),
    ("apoyo neutro", "El pie de delante adelantado en línea hacia la red: de lado a la red."),
    ("base", "Distancia entre los pies: más ancha da más estabilidad para girar y empujar."),
    ("pivote", "Girar sobre la punta del pie de atrás levantando el talón al soltar la cadera: la punta se queda apoyada."),
    ("orientación del pie", "Hacia dónde apunta el pie (del talón al dedo gordo) respecto a la línea de fondo: 0° paralelo, 90° hacia la red."),
    ("separación hombros–cadera", "Cuánto giran los hombros más que la cadera en el armado (también «X-factor»): el tronco enrollado como un muelle."),
    ("X-factor", "Lo mismo que la separación hombros–cadera."),
    ("cadena cinética", "Orden en que se mueve el cuerpo: piernas → cadera → tronco → brazo → raqueta."),
    ("retraso de la raqueta", "La raqueta se queda atrás respecto al antebrazo al empezar a acelerar (también «lag»): luego sale como un látigo."),
    ("lag", "Lo mismo que el retraso de la raqueta."),
    ("cara de la raqueta", "Hacia dónde miran las cuerdas: cerrada = hacia el suelo, abierta = hacia el cielo."),
    ("brazo libre", "El brazo que no lleva la raqueta (en una diestra, el izquierdo)."),
    ("catch", "Recoger el brazo libre hacia el pecho tras el impacto: frena ese lado y acelera la raqueta."),
    ("limpiaparabrisas", "Terminación en la que el antebrazo gira por delante del cuerpo, como un limpiaparabrisas, sin subir al hombro."),
    ("liftado", "Golpe con efecto hacia delante (de abajo arriba): la bola baja antes y bota alta."),
    ("cortado", "Golpe de arriba abajo con efecto hacia atrás: la bola va baja y bota poco."),
    ("plano", "Golpe casi sin efecto: la bola va recta y rápida."),
    ("bote", "Cuando la bola toca la pista en tu lado antes de golpearla."),
    ("mediana", "El valor del medio de sus golpes: la mitad están por encima y la mitad por debajo."),
    ("provisional", "Valor de menos de 12 golpes suyos: orientativo, puede cambiar con más golpes."),
    ("medida ruidosa", "Medida que cambia bastante entre fotogramas vecinos: el valor es aproximado."),
    ("no fiable desde la tele", "La cámara de la tele no permite medirlo bien; no se da como valor suyo."),
    ("foco", "En qué fijarte al practicar: algo de fuera (la bola, la raqueta, una marca), no tu cuerpo; se aprende antes."),
    ("bucle", "Camino de la cabeza de la raqueta en la preparación: sube, va atrás y cae por debajo de la bola sin pararse (también «loop»)."),
    ("loop falso", "Bucle en el que la raqueta sube y se queda parada arriba antes del swing."),
    ("recto atrás", "Preparación en la que la raqueta va atrás sin subir (sin bucle)."),
    ("giro de bloque", "Hombros, tronco y raqueta giran juntos al empezar la preparación (también «unit turn»)."),
    ("doble flexión", "Impacto con el codo doblado (menos de 135°), frente al brazo recto."),
    ("pico del bote", "El punto más alto de la bola después de botar."),
    ("paso cruzado", "Paso en el que el pie de fuera pasa por delante del otro: cubre más pista en menos pasos."),
    ("estiramiento-acortamiento", "Un músculo que se estira justo antes de contraerse da más fuerza; una pausa larga entre las dos cosas lo pierde."),
    ("pat the dog", "Al final del armado, cuerdas mirando al suelo, como si se acariciara a un perro con la raqueta."),
    ("gira, atrás, golpe", "Ritmo en tres palabras: girar al ver la bola, raqueta atrás y golpe, sin silencios."),
    ("sombras", "Hacer el golpe sin bola (también «shadow swing»), para fijar el movimiento."),
    ("dentro-fuera", "Derecha desde el lado del revés hacia la esquina cruzada de la rival (invertida cruzada)."),
    ("dentro-dentro", "Derecha desde el lado del revés hacia la línea paralela (invertida paralela)."),
    ("empuñadura", "Cómo se coge la raqueta (este, semioccidental, occidental…): en la tele la mano mide 20-40 px y no se ve."),
    ("% de altura", "Distancias en proporción a la altura de la persona: así sirven para ti aunque midas distinto."),
]


# «La lección»: each phase taught as the pro apps do (video first, few keys): her stroke looping around
# the phase with what matters drawn on it, and at most 3 keys, the first ones of this list that have a
# value of hers that can be trusted in the chosen strokes. mark = what is drawn on the video:
# hand (shoulder line, hand and racket head), lines (shoulder and hip lines), heights (head and hips
# against the ready position), base (feet distance on the court), skel (the skeleton only).
# 14-11 (R39): the lesson's «Cómo» in one line (design §1.5: «una línea de Cómo»), at most 12 words; the whole cue
# stays in «Más» and in every other screen. Before, the first sentence of the cue (up to 25 words) made up to 124 words
# of keys in a phase (the audit allows 120).
LESSON_CUE = {
    "footwork.split_landing_vs_opp_s": "Aterriza justo cuando golpea la rival.",
    "ready.hip_height": "Rodillas flexionadas y peso delante, listo para salir.",
    "stroke.takeback_vs_net": "Empieza a girar en cuanto sepas que es derecha.",
    "takeback.hands_apart": "Empieza a girar con la mano libre en la raqueta.",
    "takeback.shoulder_turn": "Gira hombros y tronco juntos, como un bloque.",
    "acceleration.elbow_non": "Al acelerar, el brazo libre empieza a plegarse.",
    "impact.wrist_non_lateral": "Mano libre plegada cerca del cuerpo, sin cruzar.",
    "class.takeback": "Prepara con su forma (la de arriba), sin pararte atrás.",
    "stroke.takeback_vs_bounce": "Empieza a girar antes de que la bola bote.",
    "loaded.elbow_non": "Brazo libre casi estirado, señalando la bola.",
    "loaded.com_over_feet": "Al armar, peso sobre la pierna del lado de la raqueta.",
    "loaded.wrist_dom_vs_shoulder": "En el armado, la mano como ella, no sobre la cabeza.",
    "stroke.wrist_drop": "Deja caer la raqueta por debajo de la bola.",
    "stroke.acceleration_vs_bounce": "Acelera cuando la bola sube tras botar.",
    "stroke.swing_low_to_high": "Sube la raqueta de abajo arriba a través de la bola.",
    "stroke.racket_lag_deg": "Deja la raqueta atrás mientras el brazo va hacia delante.",
    "impact.wrist_dom_lateral": "Deja entre el cuerpo y la bola la distancia que deja ella.",
    "impact.wrist_dom_vs_hip": "Golpea entre la cintura y el pecho.",
    "impact.elbow_dom": "Golpea con el brazo como ella: recto o flexionado, siempre igual.",
    "stroke.weight_shift": "Pasa el peso del pie de atrás al de delante.",
    "stroke.head_motion_cm": "Cabeza quieta, mirando el impacto hasta después de golpear.",
    "stroke.contact_vs_top": "Golpea en el momento del bote en que golpea ella.",
    "impact.base_court_m": "Pies a la distancia a la que los tiene ella.",
    "stroke.swing_rise_after": "Atraviesa la bola: la raqueta sigue subiendo y hacia delante.",
    "class.finish": "Termina como ella en esa situación.",
    "finish.wrist_dom_vs_shoulder": "Termina con la mano a la altura de ella.",
    "finish.elbow_dom_vs_shoulder": "Termina con el codo a la altura de ella.",
    "class.finish_trunk": "Termina con el tronco girado como ella en ese golpe.",
    "class.catch_racket": "Si ella lo hace, recoge la raqueta con la mano libre.",
    "footwork.recovery_to_centre_m": "Vuelve al centro antes de que la bola llegue a la rival.",
    "class.recovery_first_step": "Lejos del centro, paso cruzado; cerca, pasos laterales.",
    "footwork.split_again_vs_opp_s": "Recupera y vuelve a caer del split al golpe rival.",
    "stroke.last_plant_vs_bounce": "Llega pronto: el último pie, firme cuando bota la bola.",
}
LESSON_CUE_MAX_WORDS = 12

LESSON = {
    "ready": ("base", ["footwork.split_landing_vs_opp_s", "class.ready_hands", "ready.hip_height", "ready.base_width"]),
    "takeback": ("lines", ["stroke.takeback_vs_net", "takeback.hands_apart", "stroke.takeback_vs_first_step", "takeback.shoulder_turn", "class.takeback", "stroke.takeback_vs_bounce"]),
    "loaded": ("hand", ["stroke.loaded_vs_bounce", "loaded.shoulder_turn", "loaded.elbow_non", "loaded.racket_tip_vs_head", "loaded.com_over_feet", "loaded.x_factor", "loaded.wrist_dom_vs_shoulder"]),
    "acceleration": ("heights", ["stroke.wrist_drop", "stroke.shoulders_open_first", "stroke.hip_rise", "chain.proximal_to_distal", "stroke.acceleration_vs_bounce", "stroke.swing_low_to_high", "stroke.racket_lag_deg", "acceleration.elbow_non"]),
    "impact": ("base", ["impact.wrist_dom_lateral", "impact.wrist_dom_vs_hip", "impact.elbow_dom", "stroke.weight_shift", "stroke.head_motion_cm", "stroke.contact_vs_top", "impact.base_court_m", "impact.wrist_non_lateral"]),
    "extension": ("skel", ["extension.arm_extension", "stroke.swing_rise_after", "extension.wrist_non_lateral"]),
    "finish": ("hand", ["class.finish", "finish.wrist_dom_vs_shoulder", "finish.head_over_base", "class.finish_trunk", "class.catch_racket", "finish.elbow_dom_vs_shoulder"]),
    "recovery": ("base", ["footwork.recovery_start_s", "footwork.recovery_to_centre_m", "class.recovery_first_step", "footwork.rear_leg_step_after",
                          "footwork.split_again_vs_opp_s"]),
    "feet": ("base", ["footwork.first_step_s", "class.stance_impact", "footwork.adjustment_steps", "stroke.last_plant_vs_bounce", "class.approach_main", "footwork.crossover_steps"]),
}
# «Cómo comprobarlo»: how the user checks the key on court, without a lab (a partner, a mark, a phone). 06-12 (#211): never
# a fixed direction or size her value may contradict (it said «la mano por debajo del hombro» whatever hers was): the
# check points at her value, in «Cómo hacerlo tú» (TARGETS)
CHECKS = {
    "footwork.split_landing_vs_opp_s": "Que un compañero diga «ya» cuando golpea: ¿estás cayendo del salto en ese instante? 8 de 10 = conseguido.",
    "class.ready_hands": "Grábate de espaldas en la espera: compara la posición de tus manos con la suya en el vídeo.",
    "ready.hip_height": "Frente a un espejo, marca la altura de tu cadera en la espera y compárala con la suya a tu escala.",
    "ready.base_width": "Mira tus pies en la espera: separados lo que marca su valor («Cómo hacerlo tú»).",
    "stroke.takeback_vs_net": "Di «giro» cuando la bola cruce la red: si ya estás de lado al decirlo, está bien. 8 de 10.",
    "stroke.takeback_vs_bounce": "Al botar la bola en tu campo, ¿ya has empezado a girar? Que alguien lo mire 10 bolas.",
    "takeback.shoulder_turn": "Grábate desde detrás: en la preparación tu espalda debe empezar a verse, como la suya.",
    "class.takeback": "Grábate de lado a cámara lenta y compara la forma que dibuja la cabeza de la raqueta con la suya.",
    "stroke.takeback_vs_first_step": "En bolas abiertas, ¿giras ya en el primer paso? Grábate desde detrás.",
    "stroke.loaded_vs_bounce": "Que alguien mire o grábate de lado: al botar la bola, ¿estás ya armado? 8 de 10 = conseguido.",
    "loaded.wrist_dom_vs_shoulder": "Para en el armado frente a un espejo: la mano respecto a la línea del hombro donde marca su valor («Cómo hacerlo tú»).",
    "loaded.racket_head_vs_wrist": "Para en el armado frente a un espejo: la cabeza de la raqueta respecto a tu mano donde marca su valor («Cómo hacerlo tú»).",
    "loaded.elbow_non": "Para en el armado: el brazo libre casi estirado señalando la bola.",
    "loaded.shoulder_turn": "Grábate desde detrás en el armado: tu espalda debe verse como la suya.",
    "stroke.wrist_drop": "Grábate de lado: antes de ir hacia la bola la mano tiene que bajar por debajo de la altura del golpe.",
    "stroke.shoulders_open_first": "Grábate desde detrás a cámara lenta: la cadera empieza a girar antes que los hombros.",
    "stroke.hip_drop_cm": "Marca en un espejo la altura de tu cadera en la espera: baja lo que baja ella antes de golpear.",
    "stroke.swing_low_to_high": "Golpea por encima de una cuerda a 1 m sobre la red: si la bola pasa y entra, la subida es buena.",
    "stroke.racket_lag_deg": "Grábate de lado a cámara lenta: al empezar el swing, la raqueta va por detrás de la mano.",
    "impact.wrist_dom_lateral": "Pon una raqueta en el suelo marcando su distancia: golpea sin pisarla y sin encogerte.",
    "acceleration.elbow_non": "Grábate desde detrás a cámara lenta: al soltar la raqueta, el codo del brazo libre como marca su valor («Cómo hacerlo tú»).",
    "impact.wrist_non_lateral": "Para en el impacto frente a un espejo: la mano libre, respecto a tu cadera, donde marca su valor («Cómo hacerlo tú»).",
    "impact.wrist_dom_vs_hip": "Que alguien mire a qué altura golpeas: la que marca su valor («Cómo hacerlo tú»).",
    "stroke.contact_vs_top": "Di «arriba» cuando la bola llegue a lo más alto tras botar: golpea, respecto a ese «arriba», cuando marca su valor («Cómo hacerlo tú»).",
    "impact.base_court_m": "Marca su distancia entre los pies con dos conos: golpea con un pie junto a cada uno.",
    "stroke.head_motion_cm": "Golpea y sigue mirando el punto de impacto hasta oír el bote en el otro campo.",
    "stroke.head_still_after_cm": "Grábate desde detrás: tras el contacto, la cabeza sigue en su sitio mientras el brazo termina; di «uno» antes de levantarla. 8 de 10.",
    "impact.elbow_dom": "Para en el impacto frente a un espejo: el codo como el suyo.",
    "extension.arm_extension": "Tras golpear, deja la raqueta apuntando al objetivo un instante antes de terminar.",
    "extension.wrist_non_lateral": "Al terminar, la mano libre tiene que estar recogida delante del pecho.",
    "stroke.hip_rise": "Termina el golpe de puntillas: si subes, has empujado con las piernas.",
    "class.finish": "Quédate quieto en la terminación 2 s y compara dónde acaba tu raqueta con la suya.",
    "finish.wrist_dom_vs_shoulder": "Quédate 2 s en la terminación: la mano respecto a tu hombro donde marca su valor («Cómo hacerlo tú»).",
    "finish.elbow_dom_vs_shoulder": "Quédate 2 s en la terminación frente a un espejo: el codo respecto a tu hombro donde marca su valor («Cómo hacerlo tú»).",
    "finish.head_over_base": "Quédate 2 s en la terminación sin moverte: si te caes hacia atrás, el peso no ha pasado.",
    "class.finish_trunk": "Al terminar, mira hacia dónde apunta tu pecho y compáralo con el suyo.",
    "footwork.recovery_start_s": "Golpea y vuelve al centro antes de que el compañero golpee: si llegas, está bien.",
    "class.recovery_first_step": "Desde la esquina, cuenta tus pasos de vuelta: primero cruzado si estás lejos.",
    "footwork.split_again_vs_opp_s": "Golpea y recupera; que el compañero diga «ya» al volver a golpear: ¿estás cayendo del salto? 8 de 10 = conseguido.",
    "footwork.rear_leg_step_after": "Tras golpear, ¿la pierna de atrás pasa adelante como en ella?",
    "footwork.adjustment_steps": "Cuenta tus pasos cortos justo antes de golpear: los suyos son la referencia.",
    "class.approach_main": "En bolas lejanas, ¿cruzas o corres? En cercanas, ¿pasos laterales?",
    "footwork.first_step_s": "A la señal del compañero, ¿sale el primer paso nada más caer del split?",
    "footwork.crossover_steps": "De banda a banda, cuenta tus pasos cruzados: los suyos son la referencia.",
    "stroke.last_plant_vs_bounce": "Di «bote» en voz alta: en ese instante, ¿tu último pie ya está apoyado?",
    "stroke.loaded_vs_last_plant": "Grábate en bolas abiertas: al apoyar el último pie, ¿estás ya armada?",
    "class.back_at_impact": "Grábate desde atrás: en el impacto, ¿vas hacia la valla del fondo? Debería verse parada o avanzando.",
    "class.catch_racket": "Al terminar, ¿tu mano libre agarra el cuello de la raqueta?",
    "takeback.hands_apart": "Grábate desde detrás: al empezar a girar, ¿tu mano libre sigue en el cuello de la raqueta? 8 de 10.",
    "loaded.com_over_feet": "Para en el armado: ¿puedes levantar el pie del otro lado sin caerte? Entonces el peso está atrás.",
    "chain.proximal_to_distal": "Grábate de lado a cámara lenta: la cadera se mueve antes que el pecho y el pecho antes que el brazo.",
    "stroke.swing_rise_after": "Tras golpear, la raqueta pasa por encima de una raqueta que sujeta un compañero 1 m delante. 8 de 10.",
    "footwork.recovery_to_centre_m": "Golpe y vuelta: ¿tocas el cono del centro antes de que golpee el compañero? 8 de 10.",
    "stroke.weight_shift": "Golpea y quédate 2 s en la terminación: el peso tiene que estar sobre el pie de delante.",
    "stroke.acceleration_vs_bounce": "Di «bote» y «ya» en voz alta: «ya» cuando empiezas a acelerar, con el ritmo de ella.",
    "loaded.racket_tip_vs_head": "Para en el armado frente a un espejo lateral: la punta de la raqueta a la altura de tu cabeza que marca su valor.",
    "loaded.x_factor": "Grábate desde detrás en el armado: tus hombros más girados que tu cadera, como ella.",
    "class.stance_impact": "Mira tus pies al golpear: ¿usas el apoyo que usa ella en esa situación?",
}

# the focus of a phase is coaching knowledge; when what SHE does is outside it, the screen says so
# (key, low, high): her median outside [low, high] → «regla general; ella: …»
FOCUS_CHECK = {"ready": ("footwork.split_landing_vs_opp_s", -0.1, 0.1), "loaded": ("stroke.loaded_vs_bounce", -0.1, 0.1),
               "takeback": ("stroke.takeback_vs_net", -9.0, 0.05)}

# «Su ritmo, distancia y peso»: the four moments of her timing with the ball and where the ball is
# against her body, in one place (her medians in the chosen strokes; same values as the phase cards)
RHYTHM = [("stroke.takeback_vs_net", "Empieza a girar"), ("stroke.loaded_vs_bounce", "Armado completo"),
          ("stroke.acceleration_vs_bounce", "Empieza a acelerar"), ("stroke.contact_vs_top", "Golpea"),
          ("impact.wrist_dom_lateral", "Distancia a la bola"), ("impact.base_court_m", "Base al golpear"),
          ("stroke.weight_shift", "Peso del armado al impacto")]

# «Si te pasa…»: a symptom of the user's own forehand → the usual causes (coaching knowledge: ITF,
# Crespo-Reid, Tennis Australia) → the checkpoints of hers to compare with, each linked to its card
SYMPTOMS = [
    ("Llegas tarde: golpeas con la bola a tu lado", "Casi siempre es preparar tarde: el giro empieza cuando la bola ya ha botado. "
     "Golpear tarde también se ve después: la bola ya cayendo y el golpe que te empuja hacia atrás.",
     ["stroke.takeback_vs_net", "stroke.loaded_vs_bounce", "footwork.split_landing_vs_opp_s", "class.back_at_impact",
      "class.ball_phase", "stroke.contact_vs_top"]),
    ("La bola se va a la red", "Swing plano o hacia abajo, raqueta que no baja por debajo de la bola, o golpear la bola cayendo y baja.",
     ["stroke.swing_low_to_high", "stroke.wrist_drop", "stroke.contact_vs_top"]),
    ("La bola se va larga", "Cara abierta en el contacto, peso hacia atrás o terminación que no sube. Golpear tarde lleva a lo mismo: "
     "si la bola ya cae o vas retrocediendo, sale hacia arriba y larga.",
     ["impact.face_tilt", "stroke.weight_shift", "finish.wrist_dom_vs_shoulder", "class.back_at_impact", "class.ball_phase",
      "stroke.contact_vs_top"]),
    ("El golpe sale sin peso, solo de brazo", "Sin carga de piernas, giro corto, pausa arriba o los hombros se abren antes que la cadera. "
     "La pausa arriba no es medible desde la tele (validación: la mano quieta no dice si la raqueta se para).",
     ["stroke.hip_drop_cm", "loaded.shoulder_turn", "stroke.shoulders_open_first"]),
    ("Te caes hacia atrás al terminar", "El peso no pasa al pie de delante o se golpea retrocediendo.",
     ["stroke.weight_shift", "finish.head_over_base", "stroke.feet_move_m"]),
    ("Golpeas encogido, pegado al cuerpo", "Distancia mal calculada: faltan los pasos cortos de ajuste al final.",
     ["impact.wrist_dom_lateral", "footwork.adjustment_steps", "impact.elbow_dom"]),
    ("Cada golpe sale distinto (sin control)", "Cabeza que se mueve en el impacto, pies que siguen moviéndose al golpear o base inestable.",
     ["stroke.head_motion_cm", "stroke.feet_move_m", "impact.base_court_m"]),
]
SYMPTOMS_SOURCE = "Conocimiento de entrenadores (ITF: Crespo y Reid; Tennis Australia), no datos suyos; sus valores, al lado"
# signs of hitting late measured in her strokes (coaches: hitting late makes the ball rise and go long, and
# the stroke pushes you back; Olivari, «3 fundamentos», 8:09-11:10): the share of her strokes of the
# chosen situation with that value of an existing measure, with one of them to watch. (key, value, words)
LATE_SIGNS = [("class.back_at_impact", True, "golpea retrocediendo"),
              ("class.ball_phase", "bola cayendo", "toma la bola cayendo")]
# per symptom: «shares» = those signs; «errors» = where her own errors go (net / long / wide), from the
# ball after her stroke (outcome.shot_outcome, court_metrics.shot_landing): probable, as everywhere
SYMPTOM_EXTRAS = {"Llegas tarde: golpeas con la bola a tu lado": {"shares": LATE_SIGNS},
                  "La bola se va larga": {"shares": LATE_SIGNS},
                  "La bola se va a la red": {"errors": True}}
# fewer errors with a known outcome than this in the chosen strokes: «pocos datos», no split given
ERRORS_MIN = 5


def content() -> dict:
    """Everything static the «Aprende su derecha» screen needs."""
    return {"phases": PHASES + [FEET], "conditions": {k: {"name": n, "levels": lv} for k, (n, lv) in CONDITIONS.items()},
            "relax": RELAX_ORDER, "not_tv": NOT_FROM_TV, "source": SOURCE,
            "plan": [{"theme": th, "key": k, "title": ti, "why": w} for th, k, ti, w in PLAN],
            "targets": TARGETS, "glossary": GLOSSARY, "rhythm": RHYTHM,
            "symptoms": [{"s": sy, "why": w, "keys": k, **{x: [list(t) for t in v] if isinstance(v, list) else v
                                                          for x, v in SYMPTOM_EXTRAS.get(sy, {}).items()}}
                         for sy, w, k in SYMPTOMS], "symptoms_source": SYMPTOMS_SOURCE, "errors_min": ERRORS_MIN,
            "lesson": {k: {"mark": m, "keys": ks} for k, (m, ks) in LESSON.items()}, "lesson_cue": LESSON_CUE, "checks": CHECKS,
            "focus_check": FOCUS_CHECK, "why": _why()}


def _why() -> dict:
    """The «por qué» of each checkpoint with its source (explain.COACH), for the lesson."""
    from .explain import COACH
    return {c["key"]: list(COACH[c["key"]]) for ph in PHASES + [FEET] for c in ph["checkpoints"] if c["key"] in COACH}


def covered_matrix_items() -> set[str]:
    return {it for ph in PHASES + [FEET] for c in ph["checkpoints"] for it in c["covers"]}


# items of the user's matrix answered by a situation the user chooses (section 1 of the screen) or by
# the match itself, and those answered in «lo que la tele no permite medir»
BY_CONDITION = {"Adaptación a bola rápida, corta, alta, abierta": "ball_speed", "Dirección: cruzado, paralelo, dentro-fuera, dentro-dentro": "shot_type",
                "Golpe plano, liftado o cortado": "swing", "Botepronto (media volea)": "contact_type", "Volea de derecha": "contact_type",
                "Apoyo en suspensión (salto)": "movement", "Superficie de la pista": "surface"}


def matrix_places(rows: list[dict]) -> dict:
    """element of the user's matrix → where «Aprende su derecha» answers it (None = nowhere)."""
    cov = {}
    for ph in PHASES + [FEET]:
        for c in ph["checkpoints"]:
            for it in c["covers"]:
                cov.setdefault(it, []).append(f"{ph['title']} › {c['label']}")
    cov = {k: "; ".join(v) for k, v in cov.items()}
    nm = " ".join(w for w, _ in NOT_FROM_TV).lower()
    out = {}
    for r in rows:
        e = r["element"]
        if e in cov:
            out[e] = cov[e]
        elif e in BY_CONDITION:
            out[e] = f"Condición «{CONDITIONS[BY_CONDITION[e]][0]}»" if BY_CONDITION[e] in CONDITIONS else "Superficie de sus partidos (sección 1)"
        elif r["status"] == "✘" and any(w in nm for w in e.lower().replace(",", " ").split() if len(w) > 6):
            out[e] = "Lo que la tele no permite medir"
        else:
            out[e] = None
    return out
