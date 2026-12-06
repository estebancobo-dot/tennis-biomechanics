# Cola de la nube

Última vuelta: 2026-12-06 14:40 UTC · Modal: quedan 22.53 $ de 30 $ este mes (tope de la cola 29.5 $) · Kaggle: quedan 28.0 h de GPU esta semana (tope 28 h; Kaggle dice 0.0 h usadas de 30.0, se renueva 2026-12-12 00:00)

| Trabajo | Acción | Partido | Estado | Dónde | Nota |
|---|---|---|---|---|---|
| medir_raqueta_trt | medir |  | hecho | kaggle |  |
| medir_raqueta_trt_b | medir |  | hecho | kaggle |  |
| medir_video_nvdec | medir | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v17 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v18 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: la v19 comprueba lo mismo (el dispositivo y la subida) y además las 2 T4: 0,9 h de cuota ahorradas y una plaza libre; si la v19 sale distinta, se repite para aislar la causa |
| comparar_gauff_v16b_v18 | comparar |  | error |  | cancelado: sin la v18 (ver arriba) |
| prueba_gauff_v19 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v16b_v19 | comparar |  | hecho | github | idéntica; 16 etapas iguales; strokes.json: 28 de 28/28 golpes emparejados; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| perfil_gauff_fina | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v20 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v19_v20 | comparar |  | hecho | github | idéntica; 16 etapas iguales; strokes.json: 28 de 28/28 golpes emparejados; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| prueba_gauff_v21_calidad | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v20_v21 | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.finish, racket_track, technique.pose.impact, technique.pose.acceleration; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.phases.ready.hands_apart, technique.jitter.loaded.front_foot_angle_deg, technique.phases.ready.base_width, technique.phases.impact.hip_tilt |
| comparar_gauff_v20_v21b | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.ready, technique.pose.impact, technique.pose.acceleration, technique.pose.loaded; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.phases.ready.racket_head_vs_wrist, technique.jitter.ready.hip_turn, technique.jitter.ready.face_tilt, technique.jitter.impact.face_tilt |
| comparar_gauff_v20_v21c | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.loaded, technique.pose.acceleration, technique.pose.impact, racket_track; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.pose.loaded, technique.phases.loaded.x_factor, technique.jitter.ready.arm_extension, technique.phases.ready.base_width |
| comparar_gauff_v20_v21d | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.loaded, technique.pose.finish, technique.pose.extension, technique.pose.ready; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.pose.takeback, technique.jitter.ready.shoulder_turn, technique.phases.ready.shoulder_turn, face.takeback.tilt_deg |
| prueba_gauff_v22 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v23_calidad | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v22_v23 | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.acceleration, technique.pose.finish, racket_track, technique.pose.ready; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.phases.ready.racket_angle, face.acceleration.tilt_deg, technique.pose.acceleration, phases.takeback.frame |
| prueba_gauff_rtmw | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v22_rtmw | comparar |  | revisar | github | distinta; 12 etapas iguales; distintas: fine, fine_doubtful, slowmo_fine, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 2 distintos, medidas fuera de tolerancia: technique.phases.loaded.head_vs_hips, technique.phases.acceleration.x_factor, technique.phases.extension.hip_turn, phases.extension.confidence; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.phases.loaded.head_vs_hips, technique.jitter.footwork.back_heel_lift, face.finish.observed, technique.jitter.takeback.knee_non |
| comparar_gauff_v22_rtmw_b | comparar |  | revisar | github | distinta; 12 etapas iguales; distintas: fine, fine_doubtful, slowmo_fine, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 2 distintos, medidas fuera de tolerancia: metrics.non_elbow_impact_deg, technique.pose.ready, technique.phases.acceleration.wrist_dom_height, technique.phases.acceleration.x_factor; strokes.json: temblor de b frente a a ×0.99 (mediana de 4944 medidas; b tiembla menos en el 50 %); strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: face.extension.yaw_deg, technique.phases.acceleration. |
| comparar_gauff_v22_v23_b | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.ready, technique.pose.extension, technique.pose.finish, racket_track; strokes.json: temblor de b frente a a ×1.00 (mediana de 5308 medidas; b tiembla menos en el 36 %); strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.phases.takeback.hip_turn, technique.curves.hand, technique. |
| prueba_gauff_v24 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v25_calidad | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v24_v25 | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, slowmo_fine, spotting, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 3 distintos, medidas fuera de tolerancia: technique.pose.extension, technique.pose.loaded, technique.pose.finish, technique.pose.ready; strokes.json: temblor de b frente a a ×1.00 (mediana de 5308 medidas; b tiembla menos en el 36 %); strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: face.acceleration.tilt_deg, technique.pose.extension, techni |
| medir_youtube | medir |  | hecho | kaggle |  |
| prueba_gauff_v26 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v27_pose16 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v28_ocrgpu | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v26_v27 | comparar |  | revisar | github | distinta; 12 etapas iguales; distintas: fine, fine_doubtful, slowmo_fine, view_clips; strokes.json: 28 de 28/28 golpes emparejados, 1 distintos, medidas fuera de tolerancia: technique.pose.loaded, technique.pose.ready, technique.pose.extension, technique.pose.finish; strokes.json: temblor de b frente a a ×1.00 (mediana de 5310 medidas; b tiembla menos en el 32 %); strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.jitter.loaded.racket_tip_height, technique.phases.loaded.x_factor, technique.phases.loaded |
| comparar_gauff_v26_v28 | comparar |  | hecho | github | idéntica; 16 etapas iguales; strokes.json: 28 de 28/28 golpes emparejados; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| investigar_tennis_mentor | investigar |  | hecho | kaggle |  |
| investigar_tennis_mentor_voz | investigar |  | hecho | kaggle |  |
| investigar_short_usuario_306 | investigar |  | hecho | kaggle |  |
| prueba_gauff_v29_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v29_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v29_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: T24 (15-11 20:00): las partes no reutilizan lo de la anterior: la huella de un modelo lleva la fecha de su fichero y cada sesión lo baja de Modal con fecha nueva (v29_b repitió los cortes; v29_c los repetía otra vez y seguiría con lo de GPU en la CPU). Se arregla la huella (por contenido) y la prueba se repite como v30 |
| comparar_gauff_v26_v29 | comparar |  | error |  | cancelado: sin la v29_c (ver arriba) |
| medir_bola_totnet | medir |  | error | kaggle | cancelado: T15 (15-11 23:20): en CPU no cabe en las 12 h de una sesión de Kaggle: cada clip de RacketVision tiene 600 fotogramas a 60 fps (300 ventanas de TOTNet) y cada ventana tarda unos 6 s en la CPU, unas 20 h para los 40 clips (calculé mal 3-5 h); se cortaría sin resultado. Se repite en GPU (medir_bola_totnet_gpu), con la misma regla |
| medir_sapiens2 | medir | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | (de su registro) sin registro en el volumen (FileNotFoundError) |
| medir_sapiens2_b | medir | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| medir_sapiens2_rapido | medir | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v33_sapiens2 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v26_v33 | comparar |  | revisar | github | distinta; 12 etapas iguales; distintas: fine, fine_doubtful, slowmo_fine, view_clips; strokes.json: 26 de 28/28 golpes emparejados, 4 distintos, medidas fuera de tolerancia: technique.phases.finish.hands_apart, technique.phases.recovery.base_width, technique.phases.extension.elbow_dom_lateral, technique.phases.loaded.elbow_dom_vs_shoulder; strokes.json: temblor de b frente a a ×2.09 (mediana de 3861 medidas; b tiembla menos en el 29 %); strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 0 de 1/1 golpes emparejados, 2 distintos |
| prueba_gauff_v34_sapiens2 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | (de su registro) ModuleNotFoundError: No module named 'ultralytics' |
| comparar_gauff_v26_v34 | comparar |  | error |  | cancelado: sin la v34: se paró a los 5 min sin modelos (el ONNX de Sapiens2 se subió junto a /models/models/ y tapó los demás; arreglado); se compara con la v35 |
| leer_v34 | leer |  | hecho | github | leídos: runs__kaggle_prueba_gauff_v34_sapiens2__log.txt |
| prueba_gauff_v35_sapiens2 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v26_v35 | comparar |  | revisar | github | distinta; 12 etapas iguales; distintas: fine, fine_doubtful, slowmo_fine, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 2 distintos, medidas fuera de tolerancia: technique.pose.acceleration, technique.phases.acceleration.wrist_non_height, technique.pose.ready, racket_track; strokes.json: temblor de b frente a a ×1.00 (mediana de 4930 medidas; b tiembla menos en el 50 %); strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados, medidas fuera de tolerancia: technique.phases.acceleration.shoulder_abd_non, technique.footwork.steps, techniq |
| comparar_gauff_v26_v35b | comparar |  | revisar | github | distinta; 12 etapas iguales; distintas: fine, fine_doubtful, slowmo_fine, view_clips; strokes.json: 27 de 28/28 golpes emparejados, 2 distintos, medidas fuera de tolerancia: technique.pose.impact, technique.pose.extension, technique.pose.loaded, technique.pose.finish; strokes.json: temblor de b frente a a ×1.00 (mediana de 4930 medidas; b tiembla menos en el 50 %); strokes.json: temblor por familias: brazos ×0.95, muñecas ×0.98, otras ×1.00, piernas ×0.93, pies ×1.00, raqueta ×0.98, tronco ×0.98; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparej |
| leer_v26_v35 | leer |  | hecho | github | leídos: kaggle_pruebas__prueba_gauff_v26__output___prueba_tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5__strokes.json (cortado a 512 KB), kaggle_pruebas__prueba_gauff_v35_sapiens2__output___prueba_tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5__strokes.json (cortado a 512 KB) |
| medir_lejana_rfdetr | medir |  | hecho | kaggle |  |
| prueba_gauff_v36_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v36_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v36_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v32_v36 | comparar |  | hecho | github | equivalente; 15 etapas iguales; strokes.json: 28 de 28/28 golpes emparejados; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| prueba_gauff_v37_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v37_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v37_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v36_v37 | comparar |  | revisar | github | distinta; 14 etapas iguales; distintas: fine; strokes.json: 28 de 28/28 golpes emparejados, medidas fuera de tolerancia: height_scale.px; strokes.json: temblor de b frente a a ×1.00 (mediana de 5337 medidas; b tiembla menos en el 0 %); strokes.json: temblor por familias: brazos ×1.00, muñecas ×1.00, otras ×1.00, piernas ×1.00, pies ×1.00, raqueta ×1.00, tronco ×1.00; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| medir_bola_totnet_gpu | medir |  | hecho | kaggle |  |
| prueba_gauff_v30_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v30_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v30_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: T24 (15-11 21:00): la v30_b también repitió los cortes (122 s, velocidad de GPU, frente a los 516 s de la v30_a en CPU): queda otra causa además de R55; la v30_c en la CPU repetiría lo de GPU. Se diagnostica con leer_v30 |
| comparar_gauff_v26_v30 | comparar |  | error |  | cancelado: sin la v30_c (ver arriba) |
| leer_v30 | leer |  | hecho | github | leídos: runs__kaggle_prueba_gauff_v30_a__log.txt, runs__kaggle_prueba_gauff_v30_b__log.txt, kaggle_pruebas__prueba_gauff_v30_a__output___prueba_tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5__video.json, kaggle_pruebas__prueba_gauff_v30_a__output___prueba_tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5__manifest.json, kaggle_pruebas__prueba_gauff_v30_a__output___prueba_tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5__probe.json |
| prueba_gauff_v31_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v31_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v31_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: T24 (15-11 22:35): la parte c (CPU) repetía players en la CPU: la huella de players y de la pasada fina lleva fp16 solo en GPU (uses_fp16), así que en CPU no coincidía con lo de la parte b. Se cancela antes de que suba un players de CPU; se arregla (una parte usa lo que hizo la anterior) y se repite solo la parte c |
| comparar_gauff_v26_v31 | comparar |  | error |  | cancelado: sin la v31_c (ver arriba); se compara con la parte c repetida |
| prueba_gauff_v31_c2 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v26_v31c2 | comparar |  | hecho | github | equivalente; 13 etapas iguales; distintas: audio, slowmo_fine, views; strokes.json: 28 de 28/28 golpes emparejados; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| prueba_gauff_v32_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v32_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v32_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v26_v32 | comparar |  | hecho | github | equivalente; 13 etapas iguales; distintas: audio, slowmo_fine, views; strokes.json: 28 de 28/28 golpes emparejados; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful.json: 1 de 1/1 golpes emparejados |
| leer_v31 | leer |  | hecho | github | leídos: runs__kaggle_prueba_gauff_v31_a__log.txt, runs__kaggle_prueba_gauff_v31_b__log.txt |
| leer_zheng_errores | leer |  | hecho | github | leídos: output__zheng-qinwen-elena-rybakina__strokes_errores.json |
| prueba_gauff | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | modal |  |
| prueba_gauff_v16 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | en cola de Kaggle más de 10 min sin arrancar (4 intentos) |
| prueba_gauff_v16b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| gauff | partido | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: R48: con la raqueta en la CPU su pasada fina gastaría ~6 h de más; se relanza como gauff_b con el arreglo cuando la v20 lo compruebe (su pasada barata, ya en Modal, se reutiliza) |
| gauff_b | partido | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_final | prueba | tennis-yusipopen-final-sobolenko-rybakina-12-09-2026-1080r-5 | hecho | modal |  |
| final | partido | tennis-yusipopen-final-sobolenko-rybakina-12-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_sinner | prueba | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | error | kaggle | cancelado: #295: la prueba corta de un partido espera con su partido a la nube nativa (comprueba el código con el que se analizará); se repite entonces como prueba_sinner_b |
| prueba_sinner_b | prueba | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | hecho | kaggle |  |
| sinner_a | partido | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | hecho | kaggle |  |
| sinner_b | partido | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | error | kaggle | cancelado: 22-11 00:05: relanzado a las 00:04 con el giro 3D de antes; MeTRAbs acaba de pasar su regla (comparar_gauff_v36_v38: los mismos 28 golpes, X-factor 3D en 15 frente a 7, dispersión 5,2° frente a 5,6°) y Sinner se analiza una sola vez con lo elegido (#295): otra vez como sinner_b2 cuando MeTRAbs sea el de por defecto |
| sinner_b2 | partido | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | error | kaggle | (de su registro) el intérprete cayó (Segmentation fault) en gufunc.py:263 __call__; impacts.py:22 audio_onsets |
| sinner_b3 | partido | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | hecho | kaggle |  |
| sinner | partido | zverev-alexander-sinner-jannik-indian-wells-2026-semi-final | hecho | kaggle |  |
| actualizar_osaka_a | partido | us-open-2026-r4-naomi-osaka-elena-rybakina | hecho | kaggle |  |
| actualizar_osaka_b | partido | us-open-2026-r4-naomi-osaka-elena-rybakina | hecho | kaggle |  |
| actualizar_osaka | partido | us-open-2026-r4-naomi-osaka-elena-rybakina | hecho | kaggle |  |
| actualizar_pegula_a | partido | elena-rybakina-jessica-pegula-miami-2026-quarter-final | hecho | kaggle |  |
| medir_lejana_f3set | medir |  | hecho | kaggle |  |
| leer_f3set_d_lejana | leer |  | hecho | github | leídos: runs__kaggle_medir_f3set_hoy_d__log.txt |
| leer_f3set_d_dubai | leer |  | hecho | github | leídos: runs__kaggle_medir_f3set_hoy_d__log.txt |
| actualizar_pegula_b | partido | elena-rybakina-jessica-pegula-miami-2026-quarter-final | hecho | kaggle |  |
| actualizar_pegula | partido | elena-rybakina-jessica-pegula-miami-2026-quarter-final | hecho | kaggle |  |
| actualizar_zheng_a | partido | zheng-qinwen-elena-rybakina | hecho | kaggle |  |
| actualizar_zheng_b | partido | zheng-qinwen-elena-rybakina | error | kaggle | cancelado: 22-11 20:50: su análisis acabó (manifiesto en Modal: fine 19:23:58, fine_opponent 19:23:59, fine_doubtful 19:32:46; leer_zheng_b_atasco), pero el ejecutor de Kaggle dejó de leer su salida a las 19:01 y la sesión siguió abierta sin hacer nada (CPU 1 %, GPU 0 %, 1,6 GB desde las 19:44) gastando cuota de GPU. Se borra su cuaderno; actualizar_zheng_b2 lo comprueba (todo al día, sin rehacer nada) con el ejecutor arreglado |
| actualizar_zheng | partido | zheng-qinwen-elena-rybakina | hecho | kaggle |  |
| leer_zheng_b_atasco | leer |  | hecho | github | leídos: output__zheng-qinwen-elena-rybakina__registro.log, output__zheng-qinwen-elena-rybakina__manifest.json, runs__kaggle_actualizar_zheng_b__estado.json |
| actualizar_zheng_b2 | partido | zheng-qinwen-elena-rybakina | error | kaggle | cancelado: 28-11 02:15: 4,5 h en la cola de Kaggle sin arrancar (sus 2 cuadernos; la cuota, recién renovada, a 0 h). Solo iba a comprobar lo que el manifiesto de Modal ya dice (fine, fine_opponent y fine_doubtful hechos el 22-11, sin fallos ni errores; ningún código del análisis cambió): la parte de CPU de Zheng va directamente sobre lo hecho |
| informe_beta | informe |  | hecho | modal |  |
| informe_beta2 | informe |  | hecho | kaggle |  |
| informe_beta3 | informe |  | hecho | kaggle |  |
| medir_app | medir |  | hecho | kaggle |  |
| informe_beta4 | informe |  | hecho | kaggle |  |
| medir_app_b | medir |  | hecho | kaggle |  |
| leer_exportacion | leer |  | error | github | leídos: output__exportar_derecha__exportacion.json; faltan: /runs/informe/log.txt: FileNotFoundError: path "/runs/informe/log.txt" does not exist |
| leer_sinner_b2 | leer |  | hecho | github | leídos: runs__kaggle_sinner_b2__log.txt, runs__kaggle_sinner_b2__estado.json |
| informe_beta5 | informe |  | hecho | kaggle |  |
| informe_beta6 | informe |  | hecho | kaggle |  |
| medir_app_c | medir |  | error | kaggle | (de su registro) sin registro en el volumen (FileNotFoundError) |
| medir_app_d | medir |  | hecho | kaggle |  |
| medir_f3set_hoy | medir |  | error | kaggle | cancelado: 21-11 14:25: sus 3 cuadernos se quedaron «en cola» en Kaggle (desde las 10:16) mientras trabajos lanzados después arrancaban al momento; el mismo trabajo con otro nombre (medir_f3set_hoy_b) dice si es el cuaderno o el trabajo |
| medir_3d_metrabs | medir |  | error | kaggle | (de su registro) ModuleNotFoundError: No module named 'pkg_resources' |
| medir_3d_metrabs_b | medir |  | error | kaggle | cancelado: 21-11 13:10: 2 h en cola de Kaggle sin GPU libre (no empezó): su plaza, para comprobar la P100 (medir_raqueta_p100); se lanza otra vez en la GPU que sirva |
| medir_raqueta_p100 | medir |  | hecho | kaggle |  |
| medir_3d_metrabs_c | medir |  | hecho | kaggle |  |
| medir_f3set_hoy_b | medir |  | hecho | kaggle |  |
| medir_f3set_hoy_c | medir |  | error | kaggle | cancelado: 21-11 23:58: corre dos veces en Kaggle (cada vuelta caída de 23:01 a 23:31 lo volvió a lanzar: dos versiones, dos sesiones de GPU; Kaggle contó 1,78 h en una hora) y deja a sinner_b sin GPU. Se borra su cuaderno y va otra vez detrás de Sinner como medir_f3set_hoy_d |
| medir_f3set_hoy_d | medir |  | hecho | kaggle |  |
| prueba_gauff_v38_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v38_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: 21-11 20:45: sus 2 cuadernos, en cola de Kaggle desde las 15:36 sin arrancar (desde las 19:20 sin nada más en marcha): otra vez como prueba_gauff_v38_b2 |
| prueba_gauff_v38_b2 | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| prueba_gauff_v38_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | kaggle |  |
| comparar_gauff_v36_v38 | comparar |  | revisar | github | distinta; 7 etapas iguales; distintas: candidates, fine, fine_doubtful, identity, players, spotting, view_clips, views; strokes.json: 28 de 28/28 golpes emparejados, medidas fuera de tolerancia: metrics.trunk3d_model, metrics.trunk3d_readings, metrics.shoulder_turn_3d_deg, metrics.hip_turn_3d_deg; strokes.json: temblor de b frente a a ×1.00 (mediana de 5327 medidas; b tiembla menos en el 12 %); strokes.json: temblor por familias: brazos ×1.00, muñecas ×1.00, otras ×1.00, piernas ×1.00, pies ×1.00, raqueta ×1.00, tronco ×1.00; strokes_opponent.json: 0 de 0/0 golpes emparejados; strokes_doubtful |
| informe_6 | informe |  | hecho | kaggle |  |
| leer_vistas_tiempos | leer |  | hecho | github | leídos: output__zheng-qinwen-elena-rybakina__registro.log, output__elena-rybakina-jessica-pegula-miami-2026-quarter-final__registro.log |
| sonda_gpu_raqueta | medir |  | error | kaggle | cancelado: 29-11 12:15: el usuario pide parar todo hasta nuevo aviso |
| leer_f3set_nube2_dubai | leer |  | hecho | github | leídos: datasets__f3set__recall__salidas_nube2__recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin__manifest.json, datasets__f3set__recall__salidas_nube2__recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin__candidates.json |
| medir_f3set_dubai | medir |  | error | kaggle | cancelado: 28-11 08:20: 4 h en la cola de Kaggle sin arrancar (2 cuadernos), como toda sesión de GPU desde el 27-11 21:35 (la cuota a 0 h; las de CPU arrancan en 1 min). La misma en la P100 (medir_f3set_dubai_p100) dice si lo atascado son las T4 |
| medir_f3set_dubai_p100 | medir |  | error | kaggle | en cola de Kaggle más de 180 min sin arrancar (4 intentos) |
| medir_f3set_dubai_cpu | medir |  | error | kaggle | (de su registro) sin motivo en su registro |
| leer_f3set_dubai_cpu_identidad | leer |  | error | github | leídos: runs__kaggle_medir_f3set_dubai_cpu__salidas__recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin__manifest.json, runs__kaggle_medir_f3set_dubai_cpu__salidas__recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin__identity.json, datasets__f3set__recall__salidas_nube2__recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin__identity.json, runs__kaggle_medir_f3set_dubai_cpu__estado.json; faltan: /runs/kaggle_medir_f3set_dubai_cpu/salidas/recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin/candidates.json: FileNotFoundError: path "/runs/kaggle_medir_f3set_dubai_cpu/salidas/recall_20200218_w_dubai_r32_elena_rybakina_sofia_kenin/candidates.json" does not exist |
| comparar_f3set_dubai | comparar |  | error |  | cancelado: 05-12: esperan a medir_f3set_dubai_cpu, que acabó en error y no se repite: B4 es diferencia conocida y escrita (registro_decisiones.md) |
| leer_f3set_dubai_identidad | leer |  | error |  | cancelado: 05-12: esperan a medir_f3set_dubai_cpu, que acabó en error y no se repite: B4 es diferencia conocida y escrita (registro_decisiones.md) |
| prueba_gauff_v39_a | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error | kaggle | cancelado: 05-12: Kaggle no arranca ninguna sesión (tampoco de CPU); la misma prueba, entera en Modal (prueba_gauff_v40_modal) |
| prueba_gauff_v39_b | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error |  | cancelado: 05-12: Kaggle no arranca ninguna sesión (tampoco de CPU); la misma prueba, entera en Modal (prueba_gauff_v40_modal) |
| prueba_gauff_v39_c | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | error |  | cancelado: 05-12: Kaggle no arranca ninguna sesión (tampoco de CPU); la misma prueba, entera en Modal (prueba_gauff_v40_modal) |
| revisar_app | medir |  | error | kaggle | cancelado: 05-12: Kaggle no arranca ninguna sesión (> 3 h en cola, 2 cuadernos); la misma revisión en Modal (revisar_app_modal) |
| prueba_gauff_v40_modal | prueba | tennis-yusipopen-polufinal-gauff-rybakina-10-09-2026-1080r-5 | hecho | modal |  |
| revisar_app_modal | medir |  | hecho | modal |  |
| inventario_kaggle | inventario |  | hecho | github | 83 cuadernos: complete 70, error 13 |
| revisar_app_modal_b | medir |  | hecho | modal |  |
| revisar_app_modal_c | medir |  | hecho | modal |  |
| informe_7 | informe |  | hecho | modal |  |
| informe_8 | informe |  | hecho | modal |  |
| informe_9 | informe |  | hecho | modal |  |
| informe_10 | informe |  | hecho | modal |  |
| informe_11 | informe |  | hecho | modal |  |
| informe_12 | informe |  | hecho | modal |  |
| informe_13 | informe |  | hecho | modal |  |
| informe_14 | informe |  | hecho | modal |  |
| f3set_m6 | medir |  | hecho | modal | sin comparación: falta recall_validation_detector_v17.json |
| f3set_m7 | medir |  | hecho | modal | sin comparación: falta recall_validation_detector_v17.json |
| informe_15 | informe |  | hecho | modal |  |
| informe_16 | informe |  | hecho | modal |  |
| medidas_sondeo | medir |  | hecho | modal |  |
| medidas_cache4 | medir |  | hecho | modal |  |
| informe_17 | informe |  | hecho | modal |  |
| informe_18 | informe |  | en_marcha | modal |  |
| medidas_cache5 | medir |  | pendiente |  | espera a informe_18 (en_marcha) |
| f3set_m8 | medir |  | pendiente |  | espera a informe_18 (en_marcha) |
| informe_19 | informe |  | pendiente |  | espera a medidas_cache5 (pendiente), f3set_m8 (pendiente) |
