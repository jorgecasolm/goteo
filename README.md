# Goteo

Guía de bolsillo, sin conexión, para preparar y administrar medicación intravenosa en urgencias y UCI.

**App:** https://jorgecasolm.github.io/goteo/

> Herramienta de estudio y consulta. No sustituye a la prescripción, al protocolo de la unidad ni a la farmacia del hospital. Comprueba siempre la ficha técnica del laboratorio de tu envase.

## Instalar en el iPhone

1. Abre la dirección de arriba en **Safari**.
2. Toca Compartir y «Añadir a pantalla de inicio».
3. Abre Goteo desde el icono, con internet, y entra en «Mi unidad».
4. Cuando ponga «Lista sin conexión», ya funciona sin internet.

Las notas se guardan solo en el móvil. No escribas datos de pacientes.

## De dónde salen los datos

De las fichas técnicas publicadas en [CIMA](https://cima.aemps.es) (AEMPS). Junto a cada dato clínico está la sección de la ficha. Si la ficha no dice algo, la app lo indica.

«En Y» suma los datos de esta revisión: Castells Lao G, Rodríguez Reyes M, Roura Turet J, Prat Dot M, Soy Muner D, López Cabezas C. Compatibilidad de los fármacos administrados en «Y» en las unidades de cuidados intensivos: revisión sistemática. Med Intensiva. 2020;44(2):80-87. [doi:10.1016/j.medin.2018.08.004](https://doi.org/10.1016/j.medin.2018.08.004). Si contradice a una ficha técnica, la app lo marca como dato contradictorio.

## Cambiar los datos

- `datos.js`: fármacos, tablas y compatibilidad en Y.
- `fuentes/baja.py`: descarga las fichas de CIMA en `fuentes/ft/` (se ejecuta desde `fuentes/`).
- `comprueba.py`: contrasta los datos con las fichas, recalcula las tablas y sella la versión en `sw.js`. Hay que ejecutarlo después de cada cambio para que los móviles se actualicen.
