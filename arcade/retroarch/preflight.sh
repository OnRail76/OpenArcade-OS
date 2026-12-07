#!/usr/bin/env bash
# Diagnóstico del ENTORNO compartido de RetroArch. Nunca cambia el controlador.
# Las consultas OpenGL/Vulkan costosas solo se hacen una vez por sesión Live.
set -u
LOG="${1:?log destino}"
STATE="${XDG_RUNTIME_DIR:-$(dirname "$LOG")}/tcw-arcade-gpu-${UID:-$(id -u)}.txt"
{
  echo "[TCW PREVUELO] Fecha=$(date -Is) usuario=$(id -un)"
  echo "[TCW PREVUELO] DISPLAY=${DISPLAY:-unset} XAUTHORITY=${XAUTHORITY:-unset} XDG_SESSION_TYPE=${XDG_SESSION_TYPE:-unset}"
  echo "[TCW PREVUELO] LIBGL_ALWAYS_SOFTWARE=${LIBGL_ALWAYS_SOFTWARE:-unset} SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-unset} SDL_RENDER_DRIVER=${SDL_RENDER_DRIVER:-unset}"
  if command -v xprop >/dev/null 2>&1; then
    printf '[TCW PREVUELO] Gestor de ventanas: '
    timeout 2 xprop -root _NET_SUPPORTING_WM_CHECK 2>&1 | head -n 2 || true
  fi
  if [[ -f "$STATE" ]]; then
    cat "$STATE"
  else
    temp="${STATE}.$$"
    {
      if command -v glxinfo >/dev/null 2>&1 && [[ -n "${DISPLAY:-}" ]]; then
        echo '[TCW PREVUELO] OpenGL del sistema:'
        timeout 4 glxinfo -B 2>&1 | head -n 24 || true
      else
        echo '[TCW PREVUELO] glxinfo no disponible o DISPLAY ausente'
      fi
      if command -v vulkaninfo >/dev/null 2>&1; then
        echo '[TCW PREVUELO] Vulkan del sistema:'
        timeout 4 vulkaninfo --summary 2>&1 | head -n 32 || true
      fi
    } > "$temp"
    cat "$temp"
    mv -f -- "$temp" "$STATE"
  fi
  echo '[TCW PREVUELO] Fin. GPU detectada ≠ ventana de RetroArch confirmada.'
} >> "$LOG" 2>&1
