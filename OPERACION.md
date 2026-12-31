# Cómo reanudar E03 sin cargar todo el historial

Desde la raíz de WrongAgain, ejecutar en PowerShell

    python -B episodios/E03/control.py

Sin argumentos es de sólo lectura. Revisa la apertura, los cuatro MP4 originales, ambos perfiles, referencias y voces, los tiempos y los documentos generados. Informa la siguiente unidad y las operaciones inciertas. Consultar [el traspaso breve](SESSION-HANDOFF.md), [continuidad](CONTINUIDAD.md) y el apartado de esa unidad en su ficha. Las reglas de la serie siguen en [el flujo de trabajo](../../FLUJO-LEO-Y-ANA.md).

La [prueba B02.01](bloques/B02/B02.01-V01/PARTE.md) está terminada. Esperar instrucciones de Chris. El registro es local, no controla aplicaciones externas. Los scripts rodar.py, hablar.py, reparto.py y catalogo.py son históricos. No ejecutarlos al reanudar. Los tres primeros son específicos del trabajo anterior. No usar montar.py, mezclar.py o verificar.py para un bloque nuevo porque escriben en las rutas de la apertura.

## Fuentes y vistas

- El guion editable está en [guion.txt](plan/guion.txt) y [desenlace.txt](plan/desenlace.txt). Cada cabecera de toma contiene código, segundos, entorno, acción, sonido y prompt en inglés, separados por barra vertical. Las réplicas contienen intervalo local en segundos, actor L o A, modalidad V visible u O fuera de campo, texto y dirección en inglés.
- [Bloques](plan/bloques.json), [entornos](plan/entornos.json) y [acciones de B01](plan/apertura.txt) completan los datos. La apertura toma sus diálogos y cortes de los archivos verificados. Los tiempos se expresan como intervalos semiabiertos. Los tiempos futuros de voz son indicaciones de rodaje, no subtítulos definitivos.
- Tras una edición autorizada del guion ejecutar, desde la raíz, **python -B episodios/E03/preparar.py --escribir** y luego **python -B episodios/E03/control.py reconstruir**. Guardar primero la versión previa si ya se produjo una toma. Nunca reciclar un ID rodado para otra acción. Las fichas B01–B06 y los documentos derivados se sobrescriben al compilar. Los partes reales van en archivos separados.
- Las operaciones se guardan en registro/ con un JSON numerado por evento. [PROGRESO](PROGRESO.json), [PRESUPUESTO](PRESUPUESTO.json) y el traspaso breve se reconstruyen de esos eventos. El modo reconstruir no envía nada. Si hay un JSON incompleto detenerse y cotejarlo con los comprobantes. No borrar intentos para que el control pase.

## Plantilla de producción futura

1. Antes de rodar, confirmar el encargo vigente, bloque, salidas y tope. Actualizar [alcance](plan/alcance.json) únicamente conforme a instrucciones nuevas de Chris. El monto se entiende acumulado para lo nuevo desde B02. No sumar el gasto de B01. Una recarga o una aprobación artística no amplía por sí misma el encargo.
2. Revisar cuota de Codex y saldo de Google por separado. Si la cuota no está expuesta, anotar desconocida y recurrir a la lectura del usuario cuando se necesite. El 40 % anterior fue una observación para una sesión, nunca una previsión garantizada. Planificar hasta un bloque de un minuto por sesión. Comprobar de nuevo a mitad y al terminar. Acortar antes de una operación que no deje margen para descargar, revisar y documentar. Si el contexto se acerca al límite, guardar el corte en la última unidad completa. No esperar al agotamiento.
3. Crear bajo bloques/Bxx las carpetas de cada intento, por ejemplo B02.01-V01 y B02.01.R1-T01. Conservar solicitud saneada, respuesta, originales y sus huellas. Mantener separadas imagen, voz y edición. Los textos en inglés están en la ficha y el [manifiesto](plan/tomas.json). Si cambia el resultado visual, el nuevo prompt debe partir del cuadro observado.
4. Usar un solo operador. Cada solicitud futura necesita un evento inicio antes del envío y resultado al recibirla. En caso de interrupción, el intento sin resultado queda incierto. Consultar historial, archivos e ID sin lanzar otra generación. Un error o un bloqueo no es prueba de costo cero. No lanzar una variante sin reconciliar el intento y revisar autorización y margen. El registro no intercepta por sí mismo un programa externo.
5. Guardar la [ficha de control](plan/parte-toma.md) después de cada unidad, un corte de sesión si se interrumpe y un cierre por bloque con montaje acumulado y QA. Conservar las versiones previas. Para el control de arte distinguir pieza recibida, revisada, exportada y aprobada por Chris. Continuar sólo dentro de lo autorizado.

## Registro de eventos

Una persona o proceso escribe por vez. Cada archivo de entrada es un objeto JSON UTF-8. Usar rutas relativas a episodios/E03 con barras normales. Todo documento de evidencia debe existir bajo el bloque de destino. No guardar claves, cookies, datos de cuenta ni URLs firmadas. El comando **python -B episodios/E03/control.py registrar entrada.json** toma la entrada desde la carpeta del episodio, valida, agrega hora UTC y huellas, guarda una copia numerada y actualiza las vistas. El archivo de entrada puede estar en una subcarpeta. No volver a registrar una operación que ya figure en el historial.

Todos los eventos incluyen tipo, bloque y nota. Los campos que siguen son adicionales.

| tipo | Campos | Momento |
|---|---|---|
| inicio | unidad, id, permiso, modelo, solicitud, reserva_mxn | Unidad de vídeo B02.01 o voz B02.01.R1. Añadir al id sufijo -V01 o -T01. La reserva debe cubrir la salida prevista. |
| resultado | id, estado, estimado_mxn, archivo, proveedor_id | recibido requiere original e ID. fallido o cancelado sólo al confirmar lo ocurrido. Si se desconoce el costo mantener una reserva conservadora. |
| cargo | id, mxn | Sólo ante cobro atribuible. Sustituye la estimación de esa operación. |
| toma | unidad, intentos, archivo, control, empalme | Selección revisada. intentos es una lista de IDs recibidos. Adjuntar edición, parte técnico y último cuadro real. |
| corte | cuota_pct, saldo_mxn | Lecturas actuales o null. En nota, hora, fuente, pendientes y primer paso al reanudar. |
| cierre | archivo, control, empalme | Acumulado de bloque, informe y cuadro final. Requiere todas sus tomas revisadas. B07 es integración. |
| aprobacion | instruccion | Sólo el mensaje explícito del usuario sobre la entrega correspondiente. |

Ejemplo de pausa sin medición, exclusivamente ilustrativo

    {"tipo":"corte","bloque":"B02","nota":"Sin lectura verificable. Reanudar desde el puntero del registro.","cuota_pct":null,"saldo_mxn":null}

El progreso técnico avanza al cerrar un bloque, aunque su aprobación artística figure vacía. Revisar siempre la instrucción vigente antes de la siguiente operación. El último saldo conocido de 106 MXN es histórico. Las reservas de intentos abiertos, las estimaciones de intentos resueltos y los cargos confirmados no se suman dos veces. Un cambio global de saldo no sustituye un comprobante por operación. El anterior cálculo de 682,84 MXN redondeaba por separado base y margen. El registro usa un solo redondeo al final, 682,83 MXN para los 291 segundos pendientes. Es una proyección de trabajo.
