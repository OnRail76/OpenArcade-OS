#!/usr/bin/env bash
set +e
printf '====== TCW Arcade OS: diagnóstico de arranque ======\n'
printf 'Fecha: '; date -Is
printf '\n[Kernel y sistema]\n'; uname -a
printf '\n[Servicio del selector]\n'; systemctl status tcw-arcade-kiosk.service --no-pager -l -n 25
printf '\n[TTY1 enmascarado / consola de recuperacion tty3]\n'; systemctl is-enabled getty@tty1.service getty@tty3.service
printf '\n[Ejecutable y sesion PAM]\n'; ls -l /usr/local/bin/tcw-arcade-autostart /etc/systemd/system/tcw-arcade-kiosk.service /home/arcade/.hushlogin
printf '\n[Sesiones y Xorg]\n'; loginctl list-sessions --no-pager; pgrep -af 'Xorg|startx|tcw-arcade|selector.py' || true
printf '\n[Binarios]\n'; command -v startx; command -v Xorg; command -v python3
printf '\n[Supervisor, 100 últimas líneas]\n'; tail -n 100 /home/arcade/.local/state/tcw-arcade/arranque.log 2>&1
printf '\n[Selector, 60 últimas líneas]\n'; tail -n 60 /home/arcade/.local/state/tcw-arcade/selector.log 2>&1
printf '\n[Xorg logs]\n'; for f in /home/arcade/.local/share/xorg/Xorg.0.log /home/arcade/.local/share/xorg/Xorg.0.log.old; do if [ -f "$f" ]; then tail -n 80 "$f"; fi; done
printf '\n[Servicio grafico (journal)]\n'; journalctl -b -u tcw-arcade-kiosk.service --no-pager -n 80 2>&1
printf '\n[Últimos mensajes]\n'; journalctl -b --no-pager -n 50 2>&1

printf '\n[Audio de RetroArch 0.1.15]\n'
grep -E '^(audio_driver|audio_enable|audio_mute_enable|audio_volume|audio_sync|audio_latency) =' /opt/tcw-arcade-os/retroarch/retroarch.cfg || true
printf '\n[Tarjetas ALSA]\n'
aplay -l 2>&1 || true
printf '\n[Dispositivo ALSA predeterminado]\n'
aplay -L 2>&1 | head -35 || true
printf '\n[RetroArch: últimas 100 líneas]\n'
tail -100 /home/arcade/.local/state/tcw-arcade/retroarch.log 2>/dev/null || true
