# JARVIS AI v2 — Voice-controlled Android starter

## Voice input
Tap **SPEAK**, allow microphone access if Android asks, then speak. Android's speech-recognition screen converts speech to text and JARVIS runs the recognized command. This is tap-to-talk, not an always-listening wake-word service.

## Supported commands
- `help`
- `time`
- `date`
- `open youtube`
- `open google`
- `open whatsapp`
- `search latest space news`
- `call 9876543210` (opens dialer; you confirm the call)
- `email name@example.com`
- `open website example.com`

## Build APK (Linux environment)
Install Python 3, Java JDK, Android SDK/NDK, then:

```bash
pip install buildozer
buildozer android debug
```

The APK is produced in `bin/`. First build downloads Android dependencies and may take time.

## Notes
- This project is source code, not a precompiled APK.
- Speech recognition relies on an Android speech service and may need internet depending on the installed service/language.
- Always-listening "Hey Jarvis" requires a separate foreground-service implementation, persistent notification, microphone permission and battery considerations. It is not included in this starter.
- Android intentionally limits silent control of other apps. Calls, messages and sensitive actions should remain user-confirmed.
- Do not grant powerful Accessibility permissions to apps you do not trust.
