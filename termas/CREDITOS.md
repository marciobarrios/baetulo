# Termas: fuentes y licencias

- **Reparto de las salas**: panel «L'interior de les termes» del Museu de Badalona, visto en una foto del [Institut Vall d'Hebron](https://agora.xtec.cat/iesvallhebron/), y plano de la ciudad del museo («Carrer dels Arbres 3-22», fig. 1).
- **Qué se conserva y para qué servía cada sala**: audioguía del museo en [Visitmuseum](https://visitmuseum.gencat.cat/) y el blog [La Badalona Romana](https://labadalonaromanabaetulo.blogspot.com/), «Les termes».
- **Medidas**: aproximadas, ±1 m, porque se modeló sin una planta con medidas. La tesis de Clara Forn, [«Baetulo de l'origen a la fi»](https://www.tdx.cat/handle/10803/692830) (UAB, 2024), las da en las pp. 201-205: las tres salas de baño difieren 40 cm como mucho.
- **Mosaicos y pinturas**: dibujos propios, hechos con `mosaicos.py`. Imitan los originales, que se han mirado en fotos publicadas; no se ha calcado ni incluido ninguna. La orientación del recuadro de los delfines es una deducción.
- **Texturas de enlucido, piedra, tierra y madera**: [Poly Haven](https://polyhaven.com/), CC0. Se comparten con la casa, en `../casa-dofins/texturas/`.

## Qué es excavado y qué no

- **Excavado**: caldarium, tepidarium y frigidarium hasta 1 o 1,5 m de altura, los nichos, las dos piscinas, los suelos y el vestuario.
- **Deducido**: el resto de los muros, las bóvedas, las puertas, la palestra con su pórtico, el labrum y el horno.
- **Inventado**: ventanas, tejados, estucos de la bóveda, muebles y objetos. El almacén junto al vestuario no se ha recreado.

En Blender, cada objeto lleva la propiedad `evidencia`: 0 excavado, 1 deducido, 2 inventado.
