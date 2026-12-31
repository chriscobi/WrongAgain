# E03 · El lugar imposible · B02.01

31 de diciembre de 2026, 09:41–09:47 CST. Dirección y montaje en la sesión principal. Prueba solicitada por Chris, pendiente de su elección. Sólo esta escena, 00:30–00:36, cuadros [720,864). No se modificó B01.

| Versión | Audio | Control |
|---|---|---|
| [A · Flow original](E03-B02.01-Flow.mp4) | Dos voces nativas dirigidas en español mexicano. Ana entra a 2,58 s después de la detección. Leo contesta a 3,70 s. El audio conserva la cola de 37 ms de Flow. | [Archivo y medición](E03-B02.01-Flow-qa.json) · [SRT](E03-B02.01-Flow.es-MX.srt) |
| [B · Google TTS México](E03-B02.01-Google-TTS-MX.mp4) | Misma imagen. Ana a 0,32 s da la señal antes de la detección. Leo a 2,65 s, pequeña exhalación y última frase. Fin de voz antes de 4,95 s. | [Archivo y medición](E03-B02.01-Google-TTS-MX-qa.json) · [SRT](E03-B02.01-Google-TTS-MX.es-MX.srt) |

## Imagen

[Flow](https://flow.google.com/project/6114fa7c-51ec-4844-bc6b-82a07705ef72/edit/3143b849-62f4-4a0e-b801-d6be5fafe9d4) · [Solicitud en inglés y huella de entrada](solicitud.json) · [Cuadro de entrada 719](../../../revision/fin-E03-La-funcion-que-me-perdi-MX.png) · [Revisión](E03-B02.01-Flow-revision.jpg) · [Salida 863](fin-0863.png)

Omni 1.2 Flash 720p, Fotogramas, una salida. Se usó el cuadro 719 del máster como inicio sin adjuntar el vídeo completo. Fuente [0,144), sin prefijo. La placa negra se desplaza a izquierda. El latón barre el objetivo y deja ver un detector de dos remaches en diagonal. En el cuadro local 55, global 775, aparece un punto marfil a la derecha del centro. El encuadre acaba de asentarse después del impacto. Mantener punto y remaches del cuadro 863 si se autoriza continuar. Personajes fuera de campo, sin rostros, manos, miradas ni labios que cotejar.

Ambos archivos se decodificaron completos. H.264 1280 × 720, 24 fps, 144 cuadros, 6 s. Se copió la pista de vídeo sin recodificar. SHA-256 del flujo elemental H.264 en ambas copias con FFmpeg, 764f58a9c1132bf0385c9af7e051d56d238718eff014ce46f0f17c561137971b. Sin títulos ni subtítulos incrustados.

## Sonido

Las dos versiones dicen «Ahí va» y «¿Ya? Apenas se ve». Flow recibió instrucciones de acento de México sin selector de voz en Fotogramas. El doblaje usa Gemini 3.8 Flash TTS con es-419-assistant-6 y es-419-concierge-8, idénticos a los identificadores de B01. Se seleccionó T01 de Ana y T02 de Leo. La primera lectura de Leo quedó susurrada. La segunda articula mejor, conserva una leve risa de incredulidad y se acortó el silencio interno. Se conservaron motor y clic de Flow, sustituyendo las ventanas con diálogo por ambiente limpio del mismo original. Sin música. [Mezcla](doblar.py) · [Escucha desde 00:25 de B01](empalme.wav).

Comparación en orden B01, Flow y TTS con nivel ajustado por muestra. [Ana](comparacion/Ana-B01-Flow-TTS.wav) · [Leo](comparacion/Leo-B01-Flow-TTS-T02.wav) · [Medidas](comparacion/metricas-MX-T02.json). El corte de Ana de 0,40 s limita la comparación de timbre. TTS permite volver a elegir los mismos identificadores. La interpretación varía entre lecturas. Para montaje se propone B por reparto y momento de la señal. Las voces suenan más presentes en B, cuyo programa mide −18,32 LUFS frente a −22,17 LUFS en A.

## Coste y cierre

Una generación en Flow, 09:41:56 CST (15:41:56 UTC). Precio de 18 créditos, saldo de 985 a 967. Para TTS se autorizaron hasta 1 MXN y se hicieron tres lecturas. Estimación con el método de B01 a 20 MXN/USD, 0,00185 + 0,01233 + 0,01359 = 0,02777 MXN. Sin cargo liquidado verificado. Cuota de Codex desconocida. Sin solicitudes en curso ni permiso para B02.02.
