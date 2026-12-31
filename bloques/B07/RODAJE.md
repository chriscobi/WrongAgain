# B07 · Integración y entrega

[Traspaso](../../SESSION-HANDOFF.md) · [Plan](../../PLAN-RODAJE.md) · [Operación](../../OPERACION.md)

Cero segundos nuevos. Usar sólo las selecciones de B01 a B06 una vez revisadas. El montaje final conserva los fotogramas 0–719 de la apertura y termina en el cuadro 7703. Las fechas de corte no son licencias para cortar sílabas.

1. Usar las fuentes individuales por bloque. Si hay únicamente acumulados, el último ya incorpora los anteriores. No concatenar los acumulados. Omitir los prefijos heredados de cada extensión. Trabajar en una versión nueva dentro de B07.
2. Confirmar los empalmes en los cuadros 720, 2160, 3600, 5040 y 6480. Ver al menos un segundo a ambos lados, más el inicio y el final. Repetir la escucha del motivo a 02:27 aproximadamente, 02:30, 04:47 y al cierre. Comprobar que la identidad de la respuesta se entiende sin ver un rótulo.
3. Ver el máster a velocidad normal con sonido. Revisar por cuadros los diálogos rápidos. Validar caras, labios, dirección de ojos, manos, exposición, claridad de la placa y focos. Confirmar que el proyector sigue apagado cuando Leo elige la cinta.
4. Medir 321,000 s de imagen y audio, 7,704 cuadros a 24 fps, 1280 × 720, H.264, AAC estéreo a 48 kHz. El PCM previo tendrá 15,408,000 muestras por canal. Verificar picos, sonoridad, último fonema, decodificación completa y SHA-256. No cortar ni añadir negro para forzar el conteo.
5. Entregar un máster limpio. El SRT opcional va separado, revisado por escucha y con los tiempos finales. No quemar texto ni añadir placas. Guardar informe de QA, comprobantes sin secretos y cuadro final de la edición. Cerrar B07 y distinguir la revisión técnica de la aprobación artística.

El script verificar.py de la raíz del episodio conoce sólo los 720 cuadros de B01. Para B07 comprobar por separado el archivo final con FFprobe y decodificarlo con FFmpeg. No reescribir la apertura.
