#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import itertools
import subprocess
import tempfile
import shutil
from . import utils

# ============================================================
# FUNCIÓN PARA RAR - USANDO unrar.exe DIRECTAMENTE
# ============================================================
def probar_password_rar(archivo, password):
    """
    Prueba una contraseña en un archivo RAR usando unrar.exe
    """
    try:
        # Buscar unrar.exe en posibles ubicaciones
        unrar_path = None
        posibles = [
            os.path.join(os.getcwd(), 'tools', 'unrar.exe'),
            os.path.join(os.getcwd(), 'unrar.exe'),
            'unrar.exe'
        ]

        # Si estamos en Windows, buscar en Program Files
        if os.name == 'nt':
            posibles.append('C:\\Program Files\\WinRAR\\UnRAR.exe')
            posibles.append('C:\\Program Files (x86)\\WinRAR\\UnRAR.exe')

        for p in posibles:
            if os.path.exists(p):
                unrar_path = p
                break

        if not unrar_path:
            return False

        # CAMBIO IMPORTANTE: Usar 'l' (list) en lugar de 't' (test)
        # 'l' = list contents (lista el contenido, necesita password)
        cmd = [
            unrar_path, 'l',           # list contents
            '-p' + password,            # contraseña
            archivo
        ]

        # Ejecutar en silencio
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )

        # Si el comando funciona (returncode 0), la password es correcta
        return result.returncode == 0

    except subprocess.TimeoutExpired:
        return False
    except Exception:
        return False

# ============================================================
# FUNCIÓN PARA ZIP - USANDO pyzipper
# ============================================================
def probar_password_zip(archivo, password):
    """
    Prueba una contraseña en un archivo ZIP
    """
    try:
        import pyzipper
        with pyzipper.AESZipFile(archivo) as zf:
            # Intentar listar archivos - si falla, password incorrecta
            zf.namelist()
            # Intentar extraer un archivo pequeño para verificar
            zf.extractall(pwd=password.encode('utf-8'), path=tempfile.mkdtemp())
        return True
    except RuntimeError as e:
        # Error específico de contraseña incorrecta
        if "Bad password" in str(e) or "password" in str(e).lower():
            return False
        return False
    except Exception:
        return False

# ============================================================
# ATAQUE DE DICCIONARIO
# ============================================================
def ataque_diccionario(archivo, tipo, wordlist_path):
    """Realiza un ataque de diccionario"""

    print(f"\n{utils.YELLOW}Iniciando ataque de diccionario...{utils.RESET}")
    print(f"{utils.CYAN}Archivo: {archivo}{utils.RESET}")
    print(f"{utils.CYAN}Tipo: {tipo}{utils.RESET}")
    print(f"{utils.CYAN}Wordlist: {wordlist_path}{utils.RESET}\n")

    # Verificar que existe la wordlist
    if not os.path.exists(wordlist_path):
        print(utils.RED + f"Error: Wordlist '{wordlist_path}' no encontrada." + utils.RESET)
        return

    # Cargar wordlist
    try:
        with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            passwords = [linea.strip() for linea in f if linea.strip()]
    except Exception as e:
        print(utils.RED + f"Error al leer wordlist: {e}" + utils.RESET)
        return

    total = len(passwords)
    print(utils.GREEN + f"Wordlist cargada: {total} contraseñas" + utils.RESET)

    inicio_tiempo = time.time()
    encontrada = False
    contraseña_encontrada = ""

    for i, password in enumerate(passwords, 1):
        # Mostrar progreso
        if i % 10 == 0 or i == total:
            utils.mostrar_progreso(i, total, password, inicio_tiempo)

        # Probar según tipo
        if tipo == "ZIP":
            resultado = probar_password_zip(archivo, password)
        else:
            resultado = probar_password_rar(archivo, password)

        if resultado:
            encontrada = True
            contraseña_encontrada = password
            break

    print()  # Salto de línea

    if encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}✓ CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Contraseña: {utils.BOLD}{contraseña_encontrada}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f} segundos{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {i}{utils.RESET}")
    else:
        print(f"\n{utils.RED}✗ No se encontró la contraseña en la wordlist{utils.RESET}")

# ============================================================
# FUERZA BRUTA NÚMEROS
# ============================================================
def fuerza_bruta_numeros(archivo, tipo, digitos=4):
    """Ataque de fuerza bruta con números de N dígitos"""

    print(f"\n{utils.YELLOW}Iniciando fuerza bruta numérica ({digitos} dígitos)...{utils.RESET}")
    print(f"{utils.CYAN}Combinaciones posibles: {10**digitos}{utils.RESET}\n")

    total = 10**digitos
    inicio_tiempo = time.time()
    encontrada = False
    contraseña_encontrada = ""

    for i in range(total):
        password = str(i).zfill(digitos)

        # Mostrar progreso
        if i % 100 == 0 or i == total-1:
            utils.mostrar_progreso(i+1, total, password, inicio_tiempo)

        # Probar según tipo
        if tipo == "ZIP":
            resultado = probar_password_zip(archivo, password)
        else:
            resultado = probar_password_rar(archivo, password)

        if resultado:
            encontrada = True
            contraseña_encontrada = password
            break

    print()

    if encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}✓ CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Contraseña: {utils.BOLD}{contraseña_encontrada}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f} segundos{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {i+1}{utils.RESET}")
    else:
        print(f"\n{utils.RED}✗ No se encontró la contraseña{utils.RESET}")

# ============================================================
# FUERZA BRUTA COMPLETA
# ============================================================
def fuerza_bruta_completa(archivo, tipo):
    """Ataque de fuerza bruta con letras minúsculas y números"""

    print(f"\n{utils.RED}{utils.BOLD}⚠ ADVERTENCIA: Fuerza bruta completa MUY LENTA ⚠{utils.RESET}")
    print(f"{utils.YELLOW}Esto puede tomar horas/días dependiendo de la longitud{utils.RESET}")

    try:
        longitud = int(input(utils.GREEN + "Longitud máxima a probar (recomendado 4-5): " + utils.RESET))
    except:
        print(utils.RED + "Longitud no válida. Usando 4." + utils.RESET)
        longitud = 4

    caracteres = 'abcdefghijklmnopqrstuvwxyz0123456789'
    print(f"{utils.CYAN}Caracteres: {caracteres} ({len(caracteres)} posibles){utils.RESET}")

    inicio_tiempo = time.time()
    encontrada = False
    contraseña_encontrada = ""
    intentos = 0

    # Calcular total de combinaciones
    total_combinaciones = 0
    for l in range(1, longitud+1):
        total_combinaciones += len(caracteres)**l

    print(f"{utils.YELLOW}Combinaciones totales: {total_combinaciones}{utils.RESET}\n")

    for l in range(1, longitud+1):
        for combo in itertools.product(caracteres, repeat=l):
            password = ''.join(combo)
            intentos += 1

            # Mostrar progreso
            if intentos % 100 == 0:
                utils.mostrar_progreso(intentos, total_combinaciones, password, inicio_tiempo)

            # Probar según tipo
            if tipo == "ZIP":
                resultado = probar_password_zip(archivo, password)
            else:
                resultado = probar_password_rar(archivo, password)

            if resultado:
                encontrada = True
                contraseña_encontrada = password
                break
        if encontrada:
            break

    print()

    if encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}✓ CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Contraseña: {utils.BOLD}{contraseña_encontrada}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f} segundos{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {intentos}{utils.RESET}")
    else:
        print(f"\n{utils.RED}✗ No se encontró la contraseña{utils.RESET}")