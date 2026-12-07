# HOTFIX 2 — Carátula de LA NOCHE DE LOS STRIGOI

**Proyecto:** TONY C. WARE ARCADE OS 0.1.16.18 · 29 juegos

## Causa reproducida

`PREPARAR_JUEGOS_LOCALES.py instalar` verifica los seis juegos aportados y guarda **siempre** sus carátulas en `descargas_verificadas/<id>_caratula.png`, convirtiendo el material original mediante Pillow.

La carátula original de Strigoi dentro del ZIP es JPEG (`Strigoi_caratula_oficial.jpg`). `PREPARAR_CARATULAS.py` reconstruía equivocadamente el nombre de caché usando la extensión del original y buscaba `strigoi_caratula.jpg`, archivo que no existe. Las otras cinco carátulas locales tienen extensión original `.png` y no provocaban el error.

## Solución

En `PREPARAR_CARATULAS.py`, todas las referencias procedentes de `MANIFIESTO_JUEGOS_LOCALES.json` apuntan a `<id>_caratula.png`, que es el nombre de salida real de `PREPARAR_JUEGOS_LOCALES.py`. Ninguna ROM ni imagen original cambia.

## Aplicar el parche a la carpeta ya descomprimida

Descomprime el ZIP de hotfix **dentro de la raíz del proyecto**, sobrescribiendo. Desde Bazzite:

```bash
cd ~/Descargas/TONY_C_WARE_ARCADE_OS_0.1.16.18_29_JUEGOS_LIBREQUAKE_NZP_COMPLETO
unzip -o ~/Descargas/TCW_0.1.16.18_HOTFIX_2_STRIGOI_CARATULA.zip
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

El HOTFIX 2 se aplica **después** del hotfix anterior sobre la carátula de Neptuno SMS. No elimina `descargas_verificadas`, `dist` ni las descargas ya validadas. Si no has aplicado el HOTFIX 1, aplícalo primero.

## Verificación

- 3 pruebas nuevas: referencias a los seis PNG locales, lectura del JPEG original firmado, y conversión real de las seis portadas aportadas a PNG 600×846.
- 169 pruebas locales del validador completo superadas.
- Solo cambia el conversor de carátulas y se añade la regresión y este informe.
- Queda pendiente comprobar la construcción completa de ISO con Podman y el arranque en hardware real.
