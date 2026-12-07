# HOTFIX de carátulas — TONY C. WARE ARCADE OS 0.1.16.18

**Fallo corregido:** `PREPARAR_RETRO.py descargar` se detenía con
`Carátula con cabecera incompatible` al obtener la carátula de
`neptuno_ataca_sms`, incluso después de verificar el blob Git original.

**Causa:** el constructor confundía la extensión `.png` del repositorio con
el formato de los bytes de la imagen. Se comprobará ahora la firma real del
archivo (PNG/JPEG/WebP/GIF/TGA/TIFF/BMP) sin confiar en el nombre. Si difieren, imprime una
advertencia; la carátula auténtica se convierte después a PNG con Pillow
(`PREPARAR_CARATULAS.py`).

**Seguridad:** continúa siendo obligatorio que el SHA-256 o el blob Git del
original coincida exactamente con el manifiesto. Archivos HTML u otros
contenidos no gráficos siguen rechazados. No se toca ninguna ROM, ninguna
versión de juegos, ningún splash ni configuración de arranque o vídeo.

## Aplicar sobre la carpeta 0.1.16.18 ya extraída en Bazzite

Descarga el ZIP de parche, cópialo junto a tu carpeta actual y ejecútalo
DESDE DENTRO de la carpeta de 0.1.16.18:

```bash
unzip -o /ruta/al/TCW_0.1.16.18_HOTFIX_CARATULA_SMS.zip
bash validar.sh
bash CONSTRUIR_EN_BAZZITE.sh
```

La descarga se reanudará utilizando el contenido previamente verificado
que haya quedado en `descargas_verificadas/`. El archivo de carátula fallido
se descargará de nuevo y se validará por su hash antes de ser aceptado.

**Esta entrega no es una ISO precompilada ni está validada en hardware real.**
