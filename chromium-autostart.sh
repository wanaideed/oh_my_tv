#!/bin/dash
# Autostart script for kiosk mode
# Goes to: /var/lib/dietpi/dietpi-software/installed/chromium-autostart.sh

# Resolution to use for kiosk mode, should ideally match current system resolution
RES_X=$(sed -n '/^[[:blank:]]*SOFTWARE_CHROMIUM_RES_X=/{s/^[^=]*=//p;q}' /boot/dietpi.txt)
RES_Y=$(sed -n '/^[[:blank:]]*SOFTWARE_CHROMIUM_RES_Y=/{s/^[^=]*=//p;q}' /boot/dietpi.txt)

# Command line switches: https://peter.sh/experiments/chromium-command-line-switches/
# - Review and add custom flags in: /etc/chromium.d
CHROMIUM_OPTS="--kiosk --window-size=${RES_X:-1280},${RES_Y:-720} --window-position=0,0"

# Extra flags for the signage player
CHROMIUM_OPTS="$CHROMIUM_OPTS --noerrdialogs --disable-infobars --disable-session-crashed-bubble"
CHROMIUM_OPTS="$CHROMIUM_OPTS --disable-restore-session-state --disable-translate --no-first-run"
CHROMIUM_OPTS="$CHROMIUM_OPTS --start-fullscreen --incognito --autoplay-policy=no-user-gesture-required"
CHROMIUM_OPTS="$CHROMIUM_OPTS --disable-dev-shm-usage --disable-extensions --disable-plugins"
CHROMIUM_OPTS="$CHROMIUM_OPTS --disable-sync --disable-background-networking --disable-default-apps"
CHROMIUM_OPTS="$CHROMIUM_OPTS --disable-features=TranslateUI --renderer-process-limit=1"
CHROMIUM_OPTS="$CHROMIUM_OPTS --js-flags=--max-old-space-size=128"

# If you want tablet mode, uncomment the next line.
#CHROMIUM_OPTS="$CHROMIUM_OPTS --force-tablet-mode --tablet-ui"

# Home page
URL=$(sed -n '/^[[:blank:]]*SOFTWARE_CHROMIUM_AUTOSTART_URL=/{s/^[^=]*=//p;q}' /boot/dietpi.txt)

# Use "startx" as non-root user to get required permissions via systemd-logind
STARTX='xinit'
[ "$USER" = 'root' ] || STARTX='startx'

# Wait until Flask answers on port 5000 (give up after 60 seconds and open anyway)
WAITED=0
until curl -s -o /dev/null http://localhost:5000 || [ "$WAITED" -ge 60 ]; do
	sleep 1
	WAITED=$((WAITED + 1))
done

exec "$STARTX" /usr/bin/chromium $CHROMIUM_OPTS "${URL:-http://localhost:5000}"
