#!/usr/bin/env bash
# Solo arrancar el selector en el entorno Live, no en instalaciones de Xubuntu.
[[ -r /proc/cmdline ]] || exit 0
if ! grep -Eq '(boot=casper|layerfs-path=)' /proc/cmdline && ! grep -qE ' /rofs[ /]' /proc/mounts;then exit 0;fi
[[ $EUID -ne 0 ]] || exit 0
LOG="$HOME/.cache/tcw-arcade-selector.log"
mkdir -p "$(dirname "$LOG")"
# Esperar X11 del escritorio XFCE, no interferir en VT ni Plymouth.
[[ ${XDG_SESSION_TYPE:-x11} == x11 || -n ${DISPLAY:-} ]] || exit 0
# Ajuste no destructivo de la resolución solicitada, solamente si la ofrece XRandR.
if command -v xrandr >/dev/null 2>&1;then
  screen=$(xrandr --query | awk '$2=="connected"{print $1;exit}')
  if [[ -n ${screen:-} ]] && xrandr --query | grep -q '^ *1920x1080 ';then
    xrandr --output "$screen" --mode 1920x1080 || true
  fi
fi
cd /opt/tcw-arcade-os || exit 1
/usr/bin/python3 /opt/tcw-arcade-os/selector.py >> "$LOG" 2>&1
# Si termina, queda XFCE disponible; no bucle de reinicios ni ocultación splash.
