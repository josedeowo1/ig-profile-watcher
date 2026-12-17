"""Monitor de perfiles de Instagram: avisa por Telegram cuando algo cambia."""
import json
import os
import sys
import time
from pathlib import Path

import instaloader
import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
USUARIOS = [u.strip() for u in os.environ["IG_USERS"].split(",") if u.strip()]
INTERVALO = int(os.getenv("INTERVALO_SEGUNDOS", "1800"))
PAUSA = int(os.getenv("PAUSA_ENTRE_CUENTAS", "30"))

API = f"https://api.telegram.org/bot{TOKEN}"
DATOS = Path("datos")
DATOS.mkdir(exist_ok=True)
SESION = "sesion_ig"


# ---------- Telegram ----------
def _enviar(metodo, **kwargs):
    r = requests.post(f"{API}/{metodo}", timeout=30, **kwargs)
    if not r.ok:
        print(f"Telegram rechazó el envío ({r.status_code}): {r.text}")
    return r


def avisar(texto):
    _enviar("sendMessage", data={"chat_id": CHAT_ID, "text": texto})


def avisar_foto(url, texto):
    img = requests.get(url, timeout=30).content
    _enviar("sendPhoto", data={"chat_id": CHAT_ID, "caption": texto},
            files={"photo": ("perfil.jpg", img)})


# ---------- Captura de pantalla ----------
def captura_perfil(usuario):
    ruta = DATOS / f"perfil_{usuario}.png"
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            SESION, headless=True, viewport={"width": 1200, "height": 900})
        pag = ctx.new_page()
        pag.goto(f"https://www.instagram.com/{usuario}/")
        pag.wait_for_timeout(5000)
        pag.screenshot(path=str(ruta))
        ctx.close()
    return ruta


def avisar_captura(usuario, texto):
    ruta = captura_perfil(usuario)
    with open(ruta, "rb") as f:
        _enviar("sendPhoto", data={"chat_id": CHAT_ID, "caption": texto},
                files={"photo": f})


# ---------- Estado de los perfiles ----------
def estado_actual(usuario):
    loader = instaloader.Instaloader()
    p = instaloader.Profile.from_username(loader.context, usuario)
    return {
        "privada": p.is_private,
        "nombre": p.full_name,
        "bio": p.biography,
        "foto": p.profile_pic_url.split("?")[0],
        "_foto_completa": p.profile_pic_url,  # los campos con "_" no se comparan
    }


def cargar_estado(usuario):
    archivo = DATOS / f"estado_{usuario}.json"
    if archivo.exists():
        return json.loads(archivo.read_text(encoding="utf-8"))
    return None


def guardar_estado(usuario, estado):
    archivo = DATOS / f"estado_{usuario}.json"
    archivo.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")


def revisar(usuario):
    actual = estado_actual(usuario)
    anterior = cargar_estado(usuario)
    hubo_cambio = False

    if anterior:
        for campo, valor in actual.items():
            if campo.startswith("_") or valor == anterior.get(campo):
                continue
            hubo_cambio = True
            if campo == "foto":
                avisar_foto(actual["_foto_completa"],
                            f"[{usuario}] Su foto de perfil ya cambió")
            elif campo == "privada":
                if valor:
                    avisar(f"🔒 [{usuario}] ahora es PRIVADA (ya se ve así desde afuera)")
                else:
                    avisar(f"🔓 [{usuario}] ahora es PÚBLICA (ya se ve así desde afuera)")
            else:
                avisar(f"[{usuario}] Cambió '{campo}': {anterior.get(campo)} → {valor}")

    guardar_estado(usuario, actual)

    if hubo_cambio:
        try:
            avisar_captura(usuario, f"Así se ve [{usuario}] ahora")
        except Exception as e:
            print(f"Error en la captura de {usuario}:", e)


def main():
    if "prueba" in sys.argv:
        for u in USUARIOS:
            try:
                avisar_captura(u, f"Prueba de captura [{u}]")
            except Exception as e:
                print(f"Error en la captura de {u}:", e)
        return

    while True:
        for usuario in USUARIOS:
            try:
                revisar(usuario)
            except Exception as e:
                print(f"Error con {usuario}:", e)
            time.sleep(PAUSA)
        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()