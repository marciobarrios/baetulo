# Casa de l'Heura: fuentes y licencias

- **Planta, medidas, fases, pavimentos y función de las salas**: ficha 35 de la tesis UAB [«L'arquitectura domèstica de les ciutats romanes de Catalunya»](https://ddd.uab.cat/record/63200) (Ada Cortés Vicente), pp. 238-246, con plantas adaptadas de Comas/Juan 2002. Las plantas no se incluyen; solo se han leído sus medidas. La lámina de la p. 246 lleva el pie de la primera fase, pero dibuja la segunda.
- **Mosaicos**: dibujos propios, hechos con `mosaicos.py` a partir de la descripción de la ficha. No hemos encontrado un dibujo publicado en línea: el motivo está documentado, el trazo no.
- **Texturas de enlucido, piedra, tierra y madera**: [Poly Haven](https://polyhaven.com/), CC0. Se comparten con la Casa dels Dofins, en `../casa-dofins/texturas/`.

## Qué es excavado y qué no

- **Excavado**: la parte oeste del atrio con el impluvium y su pretil, las habitaciones 2 a 8 y parte de la 9, los mosaicos, los depósitos de las dos fases y los pilares del pórtico al cardo maximus. De los muros quedan los cimientos y el arranque.
- **Deducido**: los alzados, el tablinum en el eje de la entrada, la puerta de la calle, el paso entre el atrio y el peristilo, y la prensa. La prensa está documentada, pero la planta no dice dónde estaba.
- **Inventado**: las salas del este (cocina, despensa, oecus y las dos que flanquean el tablinum), el jardín y su pórtico, las ventanas, los tejados, las pinturas de las paredes y los muebles.

La ficha habla de tres depósitos de vino y la planta dibuja dos. Se han modelado tres: según la tesis de Clara Forn, [«Baetulo de l'origen a la fi»](https://www.tdx.cat/handle/10803/692830) (UAB, 2024), p. 266, en el suelo del mayor queda la marca del muro que lo dividía. Ese muro va como deducido. El triclinio 7 mide unos 55 m² según el texto y unos 65 m² según la planta: se ha seguido la planta.

En Blender, cada objeto lleva la propiedad `evidencia`: 0 excavado, 1 deducido, 2 inventado.
