#!/usr/bin/env python3
"""
Instalador automático de entorno i3 para Kali Linux / Parrot OS.
Menú simplificado de 4 opciones.
Incluye instalación de fuentes Nerd Font (FiraCode, JetBrains Mono) y FontAwesome.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

# ------------------ Colores ANSI ------------------
RED = "\033[1;31m"
GREEN = "\033[0;32m"
BLUE = "\033[1;34m"
YELLOW = "\033[1;33m"
PURPLE = "\033[1;35m"
WHITE = "\033[1;37m"
RESET = "\033[0m"


def c(color, text):
    return f"{color}{text}{RESET}"


# ------------------ Configuración ------------------
REPO_DIR = Path(__file__).resolve().parent
CONFIG_DIR = Path.home() / ".config"

CONFIG_MAP = {
    "dunst":     "dunst",
    "fastfetch": "fastfetch",
    "i3":        "i3",
    "polybar":   "polybar",
    "ranger":    "ranger",
    "rofi":      "rofi",
}

# ---- Bloque 1: Requerimientos base ----
REQUERIMIENTOS = [
    "git", "curl", "wget", "unzip", "build-essential",
    "fonts-jetbrains-mono", "papirus-icon-theme",
    "zsh", "tmux", "xclip", "feh",
]

# ---- Bloque 2: WM + barra + terminal + utilidades ----
WM_BARRA = [
    "i3", "polybar", "picom", "rofi", "dunst",
    "xss-lock", "i3lock", "brightnessctl", "acpi",
    "network-manager-gnome", "pulseaudio-utils", "pavucontrol",
    "flameshot", "scrot",
]

TERMINAL_UTILS = [
    "alacritty", "neovim", "ranger", "fastfetch", "thunar",
]

BANNER = r"""
 ██╗   ██╗███╗   ██╗████████╗███████╗██████╗ ██╗   ██╗ █████╗ ██╗     ██╗
 ██║   ██║████╗  ██║╚══██╔══╝██╔════╝██╔══██╗██║   ██║██╔══██╗██║     ██║
 ██║   ██║██╔██╗ ██║   ██║   █████╗  ██████╔╝██║   ██║███████║██║     ██║
 ██║   ██║██║╚██╗██║   ██║   ██╔══╝  ██╔══██╗██║   ██║██╔══██║██║     ██║
 ╚██████╔╝██║ ╚████║   ██║   ███████╗██║  ██║╚██████╔╝██║  ██║███████╗███████╗
  ╚═════╝ ╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝
                     i3 Installer for Kali / Parrot
"""

# ------------------ Utilidades ------------------


def run(cmd, check=False):
    print(c(BLUE, f"$ {' '.join(cmd) if isinstance(cmd, list) else cmd}"))
    subprocess.run(cmd, shell=isinstance(cmd, str), check=check)


def detect_distro():
    os_release = Path("/etc/os-release")
    if not os_release.exists():
        return "unknown"
    content = os_release.read_text().lower()
    if "kali" in content:
        return "kali"
    if "parrot" in content:
        return "parrot"
    if "debian" in content or "ubuntu" in content:
        return "debian"
    return "unknown"


def apt_install(pkgs, label):
    print(c(GREEN, f"\n[+] {label}...\n"))
    run(["sudo", "apt", "install", "-y"] + pkgs)
    print(c(GREEN, f"[+] {label} completado"))


def confirm(msg):
    return input(c(YELLOW, f"{msg} [s/N]: ")).strip().lower() in ("s", "si", "y", "yes")


# ------------------ Fuentes Nerd Font ------------------

def instalar_fuentes_nerd():
    """Instala FiraCode Nerd Font, JetBrains Mono Nerd Font y FontAwesome."""
    print(c(GREEN, "\n[+] Instalando fuentes Nerd Font...\n"))
    fonts_dir = Path.home() / ".local" / "share" / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)

    fuentes = {
        "FiraCode": "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/FiraCode.zip",
        "JetBrainsMono": "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.zip",
    }

    for nombre, url in fuentes.items():
        zip_path = fonts_dir / f"{nombre}.zip"
        print(c(WHITE, f"[*] Descargando {nombre}..."))
        run(["wget", "-q", "-O", str(zip_path), url])
        if zip_path.exists():
            run(["unzip", "-oq", str(zip_path), "-d", str(fonts_dir)])
            zip_path.unlink(missing_ok=True)
            print(c(GREEN, f"[+] {nombre} instalada"))
        else:
            print(c(RED, f"[!] No se pudo descargar {nombre}"))

    # FontAwesome desde apt (fallback si no está)
    print(c(WHITE, "[*] Instalando FontAwesome vía apt..."))
    run(["sudo", "apt", "install", "-y", "fonts-font-awesome"])

    # Refrescar caché de fuentes
    run(["fc-cache", "-fv"])
    print(c(GREEN, "[+] Fuentes instaladas y caché refrescada"))


# ------------------ Bloque 1: Requerimientos base ------------------

def bloque_requerimientos():
    print(c(GREEN, "\n[+] Bloque 1: Requerimientos base\n"))
    run(["sudo", "apt", "update", "-y"])
    apt_install(REQUERIMIENTOS, "Requerimientos base")
    instalar_fuentes_nerd()


# ------------------ Bloque 2: WM + barra + terminal + utilidades ------------------

def bloque_wm_barra():
    print(
        c(GREEN, "\n[+] Bloque 2: i3 + Polybar + Picom + Rofi + Dunst + alacritty...\n"))
    apt_install(WM_BARRA + TERMINAL_UTILS, "WM, barra, terminal y utilidades")


def bloque_configs():
    print(c(GREEN, "\n[+] Desplegando configuraciones en ~/.config...\n"))
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    for src_name, dst_name in CONFIG_MAP.items():
        src = REPO_DIR / src_name
        dst = CONFIG_DIR / dst_name
        if not src.exists():
            print(c(YELLOW, f"[!] {src_name}/ no existe, se omite"))
            continue
        if dst.exists() or dst.is_symlink():
            backup = dst.with_name(dst.name + ".backup")
            if backup.exists():
                shutil.rmtree(backup) if backup.is_dir() else backup.unlink()
            shutil.move(str(dst), str(backup))
        shutil.copytree(src, dst)
        print(c(GREEN, f"[+] {src_name}/ -> {dst}"))

    starship_src = REPO_DIR / "starship.toml"
    starship_dst = CONFIG_DIR / "starship.toml"
    if starship_src.exists():
        if starship_dst.exists():
            shutil.copy2(starship_dst, starship_dst.with_name(
                "starship.toml.backup"))
        shutil.copy2(starship_src, starship_dst)
        print(c(GREEN, f"[+] starship.toml -> {starship_dst}"))

    polybar_dir = CONFIG_DIR / "polybar"
    if polybar_dir.exists():
        for f in polybar_dir.rglob("*.sh"):
            f.chmod(f.stat().st_mode | 0o111)
            print(c(GREEN, f"[+] chmod +x {f}"))

    print(c(GREEN, "[+] Configuraciones desplegadas"))


def bloque_autostart():
    print(c(GREEN, "\n[+] Configurando autoinicio en i3/config...\n"))
    i3_config = CONFIG_DIR / "i3" / "config"
    if not i3_config.exists():
        print(c(RED, "[!] No existe ~/.config/i3/config"))
    else:
        content = i3_config.read_text()
        additions = []
        if "polybar" not in content.lower():
            additions.append(
                "exec_always --no-startup-id ~/.config/polybar/launch.sh")
        if "dunst" not in content.lower():
            additions.append("exec --no-startup-id dunst")
        if "picom" not in content.lower():
            additions.append(
                "exec --no-startup-id picom --config ~/.config/picom/picom.conf")
        if additions:
            with open(i3_config, "a") as f:
                f.write("\n# === Auto-start (installer) ===\n")
                for line in additions:
                    f.write(line + "\n")
            print(
                c(GREEN, f"[+] {len(additions)} líneas añadidas a i3/config"))
        else:
            print(c(WHITE, "[*] i3/config ya tiene las entradas necesarias"))

    # starship
    if not shutil.which("starship"):
        print(c(YELLOW, "[*] starship no está instalado"))
        if confirm("¿Instalar starship vía curl (script oficial)?"):
            run("curl -sS https://starship.rs/install.sh | sh -s -- -y")

    if shutil.which("starship"):
        shell = os.environ.get("SHELL", "")
        if "zsh" in shell:
            rc, line = Path.home() / ".zshrc", 'eval "$(starship init zsh)"'
        elif "bash" in shell:
            rc, line = Path.home() / ".bashrc", 'eval "$(starship init bash)"'
        else:
            rc, line = None, None

        if rc:
            content = rc.read_text() if rc.exists() else ""
            if "starship init" not in content:
                with open(rc, "a") as f:
                    f.write(f"\n# Starship prompt\n{line}\n")
                print(c(GREEN, f"[+] starship añadido a {rc}"))
            else:
                print(c(WHITE, f"[*] {rc} ya tiene starship"))
        else:
            print(
                c(YELLOW, "[!] Shell no reconocido, añade la línea de starship manualmente"))

    # wallpaper
    wp_dir = Path.home() / ".wallpapers"
    wp_dir.mkdir(exist_ok=True)
    print(c(WHITE, f"[*] Directorio de wallpapers: {wp_dir}"))
    print(c(YELLOW, "[!] Copia tu imagen como ~/.wallpapers/wallpaper.jpg"))
    print("    y ejecuta: feh --bg-fill ~/.wallpapers/wallpaper.jpg")

    print(c(GREEN, "[+] Auto-inicio configurado"))


# ------------------ All In One ------------------

def all_in_one():
    print(c(PURPLE, "\n[+] === ALL IN ONE: ejecutando todo ===\n"))
    bloque_requerimientos()
    bloque_wm_barra()
    bloque_configs()
    bloque_autostart()
    print(c(PURPLE, "\n[+] INSTALACIÓN COMPLETA"))
    print(c(WHITE, "    Cierra sesión y selecciona la sesión 'i3' para iniciar.\n"))


# ------------------ Menú ------------------

def menu():
    print(c(RED, BANNER))
    time.sleep(0.3)

    opciones = [
        ("1", "Instalar Requerimientos base (git, curl, fuentes, etc.)"),
        ("2", "Instalar i3 + Polybar + Picom + Rofi + Dunst, alacritty, etc."),
        ("3", "All In One (todo de una vez)"),
        ("4", "Salir"),
    ]

    for k, txt in opciones:
        time.sleep(0.1)
        print(c(BLUE, f"  {k} -> {txt}"))

    opt = input(c(YELLOW, "\n-->> ")).strip()

    if opt == "1":
        bloque_requerimientos()
    elif opt == "2":
        bloque_wm_barra()
        bloque_configs()
        bloque_autostart()
    elif opt == "3":
        all_in_one()
    elif opt == "4":
        print(c(WHITE, "Saliendo..."))
        sys.exit(0)
    else:
        print(c(RED, "[!] Opción inválida"))


# ------------------ Entry point ------------------

if __name__ == "__main__":
    if os.getuid() == 0:
        print(
            c(RED, "\n[!] No hay que ser root para ejecutar la herramienta\n"))
        sys.exit(1)

    if not any((REPO_DIR / d).exists() for d in CONFIG_MAP):
        print(
            c(RED, "[!] No se encontraron directorios de configuración junto al script"))
        print(c(YELLOW, f"    Se esperaba alguno de: {', '.join(CONFIG_MAP)}"))
        sys.exit(1)

    menu()
