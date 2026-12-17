"""Inicia sesión una vez (cuenta secundaria) y guarda la sesión en ./sesion_ig"""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        "sesion_ig", headless=False, viewport={"width": 1200, "height": 900})
    pag = ctx.new_page()
    pag.goto("https://www.instagram.com/accounts/login/")
    input("Inicia sesión y presiona Enter aquí...")
    ctx.close()