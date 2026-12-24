#!/usr/bin/env bash
# Accende un telefono Android emulato sulle macchine Linux di GitHub e aspetta che sia pronto
set -euo pipefail
SDK=${ANDROID_HOME:?}; export PATH="$SDK/cmdline-tools/latest/bin:$SDK/platform-tools:$SDK/emulator:$PATH"; immagine="system-images;android-35;google_apis;x86_64"
# i passi seguenti della prova usano adb
[ -z "${GITHUB_PATH:-}" ] || echo "$SDK/platform-tools" >> "$GITHUB_PATH"
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules > /dev/null; sudo udevadm control --reload-rules; sudo udevadm trigger --name-match=kvm
(yes || true) | sdkmanager --licenses > /dev/null 2>&1 || true; sdkmanager --install emulator platform-tools "$immagine" > /dev/null
export ANDROID_AVD_HOME="$HOME/.android/avd"; mkdir -p "$ANDROID_AVD_HOME"; echo no | avdmanager create avd -n telefono -k "$immagine" -d pixel_6 --force > /dev/null
# swangle e non swiftshader: con quello l'emulatore stesso cade (codice 139) dopo una, due o tre partite, 3 macchine su 3; con swangle e lavapipe mai in 36
nohup sh -c 'emulator -avd telefono -no-window -no-audio -no-boot-anim -no-snapshot -gpu swangle_indirect -memory 4096 -cores 4; echo "l’emulatore si è chiuso con codice $?"' > /tmp/emulatore.log 2>&1 &
timeout 60 adb wait-for-device || { tail -30 /tmp/emulatore.log; exit 1; }
for _ in $(seq 120); do [ "$(adb shell getprop sys.boot_completed 2> /dev/null | tr -d '\r')" = 1 ] && break; sleep 2; done
# appena acceso è lentissimo e la sua schermata iniziale può bloccarsi: l'avviso coprirebbe l'app e si prenderebbe il tasto Indietro
adb shell settings put global hide_error_dialogs 1
for _ in $(seq 60); do adb shell dumpsys window | grep -q 'mCurrentFocus=.*[Ll]auncher' && break; sleep 2; done; sleep 15
adb shell am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS > /dev/null
adb shell settings put global window_animation_scale 0; adb shell settings put secure immersive_mode_confirmations confirmed; adb shell input keyevent 82
echo "Android $(adb shell getprop ro.build.version.release), $(adb shell getprop ro.build.type), $(adb shell dumpsys package com.google.android.webview | grep -m1 versionName | xargs)"
