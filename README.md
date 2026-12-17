# ig-profile-watcher

Avisa por Telegram cuando cambia la privacidad, el nombre, la bio o la foto
de uno o varios perfiles de Instagram, y manda una captura del perfil.

## Instalación
```bash
pip install -r requirements.txt
playwright install chromium
cp .env.example .env   # y completa tus datos
python login.py        # una sola vez, con una cuenta secundaria
```

## Uso
```bash
python monitor.py          # queda revisando cada 30 minutos
python monitor.py prueba   # manda una captura de cada cuenta y termina
```

## Notas
- Crea el bot con @BotFather y obtén tu ID con @userinfobot.
- Escríbele `/start` a tu bot antes de usarlo.
- No bajes el intervalo de revisión: Instagram puede bloquear consultas muy seguidas.