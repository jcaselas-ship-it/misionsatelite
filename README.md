# Misión satélite

Página para clase: cuenta atrás para ver pasar la Estación Espacial Internacional, la estación china Tiangong, el Hubble y otros satélites sobre A Coruña y Galicia. En castellano, gallego e inglés.

**Ver la página:** https://jcaselas-ship-it.github.io/misionsatelite/

## Qué hace

- Mapa (o globo 3D) con la posición y la ruta de cada satélite, y la línea entre el día y la noche.
- Cuenta atrás hasta el próximo paso sobre A Coruña o justo encima de Galicia.
- Lista de pasos que podrían verse a simple vista en los próximos 10 días.
- Modo proyector para la pizarra digital y modo reto para los alumnos.
- **Más satélites:** capas de puntos que se encienden y apagan: los más brillantes, navegación (GPS, Galileo, GLONASS, BeiDou), tiempo y ciencia, y Starlink (miles de puntos; apagado de entrada).

## Archivos

- `index.html`: la página.
- `datos.json`: órbitas de los satélites con cuenta atrás (CelesTrak).
- `capas.json`, `starlink.json`: órbitas de las capas de puntos (CelesTrak, formato TLE).
- `actualizar.py`: descarga las órbitas nuevas.
- `manifest.json`, `sw.js`, `icons/`: lo necesario para instalarla como app.
- `.github/workflows/datos.yml`: ejecuta `actualizar.py` cada día a las 5:17 UTC y guarda `datos.json`.

## Puesta en marcha (una sola vez)

1. **Settings → Pages**: Source «Deploy from a branch», rama `main`, carpeta `/ (root)`.
2. **Settings → Actions → General → Workflow permissions**: «Read and write permissions».
3. **Actions → Actualizar satélites → Run workflow** para comprobar que funciona.

Si la descarga falla un día, se conservan los datos anteriores. Si los datos tienen más de 3 días, la página lo avisa e intenta descargarlos ella misma de CelesTrak.

Datos: [CelesTrak](https://celestrak.org). Mapa: © OpenStreetMap. Cálculo de órbitas: satellite.js.

## App (PWA)

Desde el móvil o el ordenador se puede instalar como app («Añadir a pantalla de inicio» o el icono de instalar del navegador). Sin conexión sigue funcionando con lo último descargado: las órbitas sirven varios días y el mapa muestra las zonas ya vistas.

Al cambiar `index.html`, sube la `VERSION` de `sw.js` para que los dispositivos cojan la versión nueva.
