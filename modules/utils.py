#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import urllib.request
import shutil
import zipfile

# Colores para la consola (definidos como variables globales, NO como utils.ALGO)
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"

def mostrar_progreso(actual, total, password_actual, inicio_tiempo):
    """Muestra una barra de progreso simple"""
    import time

    porcentaje = (actual / total) * 100
    barra_length = 40
    filled_length = int(barra_length * actual // total)
    barra = '█' * filled_length + '░' * (barra_length - filled_length)

    tiempo_transcurrido = time.time() - inicio_tiempo
    if actual > 0:
        velocidad = actual / tiempo_transcurrido
        tiempo_restante = (total - actual) / velocidad if velocidad > 0 else 0
    else:
        velocidad = 0
        tiempo_restante = 0

    # Usamos las variables de color directamente (sin utils.)
    print(f"\r{BLUE}Progreso: |{barra}| {porcentaje:.1f}% {RESET}", end="")
    print(f" {GREEN}[{actual}/{total}]{RESET} ", end="")
    print(f"{YELLOW}Vel: {velocidad:.1f} p/s Rest: {tiempo_restante:.0f}s{RESET}", end="")
    print(f" {CYAN}Probando: {password_actual[:20]}{'...' if len(password_actual) > 20 else ''}{RESET}", end="")

def instalar_unrar_automatico():
    """Intenta instalar unrar automáticamente según el SO"""
    sistema = sys.platform

    # Usamos las variables de color directamente
    print(f"\n{YELLOW}🔧 Instalando 'unrar' automáticamente...{RESET}")

    try:
        if sistema.startswith('win'):
            # Windows: Descargar y extraer UnRAR.exe
            print(f"{CYAN}📥 Descargando UnRAR para Windows...{RESET}")

            # URL oficial de UnRAR para Windows (versión 64 bits)
            url = "https://www.rarlab.com/rar/unrarw64.exe"

            # Crear carpeta tools si no existe
            tools_dir = os.path.join(os.getcwd(), 'tools')
            os.makedirs(tools_dir, exist_ok=True)

            # Ruta de destino
            destino = os.path.join(tools_dir, 'unrar.exe')

            # Descargar archivo
            print(f"{CYAN}Descargando desde {url}...{RESET}")
            urllib.request.urlretrieve(url, destino)

            print(f"{GREEN}✅ UnRAR instalado en: {destino}{RESET}")

            # Añadir al PATH temporalmente o verificar
            if not verificar_unrar():
                print(f"{YELLOW}⚠️  Añadiendo tools al PATH...{RESET}")
                # En Windows, podemos copiar también al directorio actual
                shutil.copy2(destino, os.path.join(os.getcwd(), 'unrar.exe'))
                print(f"{GREEN}✅ También copiado a: {os.path.join(os.getcwd(), 'unrar.exe')}{RESET}")

            return True

        elif sistema.startswith('linux'):
            # Linux: Usar gestor de paquetes
            print(f"{CYAN}📦 Instalando unrar con apt...{RESET}")

            # Detectar distribución
            if os.path.exists('/etc/debian_version'):
                # Debian/Ubuntu
                subprocess.run(['sudo', 'apt', 'update'], check=True)
                subprocess.run(['sudo', 'apt', 'install', '-y', 'unrar'], check=True)
            elif os.path.exists('/etc/redhat-release'):
                # Red Hat/Fedora
                subprocess.run(['sudo', 'dnf', 'install', '-y', 'unrar'], check=True)
            else:
                # Intento genérico
                subprocess.run(['sudo', 'apt', 'install', '-y', 'unrar'], check=True)

            print(f"{GREEN}✅ UnRAR instalado correctamente{RESET}")
            return True

        elif sistema.startswith('darwin'):
            # MacOS: Usar Homebrew
            print(f"{CYAN}🍺 Instalando unrar con Homebrew...{RESET}")

            # Verificar si brew está instalado
            brew_check = subprocess.run(['which', 'brew'], capture_output=True)
            if brew_check.returncode != 0:
                print(f"{RED}❌ Homebrew no está instalado. Instálalo desde https://brew.sh{RESET}")
                print(f"{YELLOW}Luego ejecuta: brew install unrar{RESET}")
                return False

            subprocess.run(['brew', 'install', 'unrar'], check=True)
            print(f"{GREEN}✅ UnRAR instalado correctamente{RESET}")
            return True

        else:
            print(f"{RED}❌ Sistema operativo no soportado para instalación automática{RESET}")
            return False

    except Exception as e:
        print(f"{RED}❌ Error durante la instalación: {e}{RESET}")
        print(f"{YELLOW}Por favor, instala unrar manualmente desde: https://www.rarlab.com/rar_add.htm{RESET}")
        return False

def verificar_unrar():
    """Verifica si unrar está disponible"""
    try:
        if sys.platform.startswith('win'):
            # En Windows, buscar en tools, directorio actual o PATH
            rutas_posibles = [
                os.path.join(os.getcwd(), 'tools', 'unrar.exe'),
                os.path.join(os.getcwd(), 'unrar.exe'),
            ]

            for ruta in rutas_posibles:
                if os.path.exists(ruta):
                    return True

            # Buscar en PATH
            return shutil.which('unrar.exe') is not None
        else:
            # En Unix, usar which
            result = subprocess.run(['which', 'unrar'], capture_output=True)
            return result.returncode == 0
    except:
        return False

def limpiar_temp():
    """Limpia la carpeta temporal"""
    temp_dir = os.path.join(os.getcwd(), 'temp')
    if os.path.exists(temp_dir):
        try:
            shutil.rmtree(temp_dir)
            os.makedirs(temp_dir, exist_ok=True)
        except:
            pass