#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import itertools
import threading
from datetime import datetime
from . import utils

# Intentar importar librerías necesarias
try:
    import pyzipper
    ZIP_DISPONIBLE = True
except ImportError:
    ZIP_DISPONIBLE = False
    print(utils.RED + "Advertencia: pyzipper no instalado. Usa: pip install pyzipper" + utils.RESET)

try:
    import rarfile
    RAR_DISPONIBLE = True
except ImportError:
    RAR_DISPONIBLE = False
    print(utils.RED + "Advertencia: rarfile no instalado. Usa: pip install rarfile" + utils.RESET)
    print(utils.YELLOW + "NOTA: rarfile necesita 'unrar' instalado en el sistema" + utils.RESET)

def probar_password_zip(archivo, password):
    """Prueba una contraseña en un archivo ZIP"""
    try:
        with pyzipper.AESZipFile(archivo) as zf:
            zf.extractall(pwd=password.encode('utf-8'), path="temp_extract")
            # Limpiar archivos temporales
            import shutil
            shutil.rmtree("temp_extract", ignore_errors=True)
            return True
    except (RuntimeError, pyzipper.BadZipFile, Exception):
        return False

def probar_password_rar(archivo, password):
    """Prueba una contraseña en un archivo RAR"""
    try:
        with rarfile.RarFile(archivo) as rf:
            rf.extractall(pwd=password, path="temp_extract")
            # Limpiar archivos temporales
            import shutil
            shutil.rmtree("temp_extract", ignore_errors=True)
            return True
    except rarfile.RarWrongPassword:
        return False
    except Exception:
        return False

def ataque_diccionario(archivo, tipo, wordlist_path):
    """Realiza un ataque de diccionario"""

    # Verificar dependencias para RAR
    if tipo == "RAR":
        from .utils import verificar_unrar, instalar_unrar_automatico

        if not verificar_unrar():
            print(f"{utils.RED}⚠️  'unrar' no está instalado en el sistema{utils.RESET}")
            respuesta = input(f"{utils.YELLOW}¿Quieres instalarlo automáticamente? (s/n): {utils.RESET}")

            if respuesta.lower() == 's':
                if not instalar_unrar_automatico():
                    print(f"{utils.RED}No se pudo instalar automáticamente. Abortando.{utils.RESET}")
                    return
            else:
                print(f"{utils.RED}Abortando. Necesitas unrar para archivos RAR.{utils.RESET}")
                return
            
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

    # Elegir función según tipo
    probar_func = probar_password_zip if tipo == "ZIP" else probar_password_rar

    inicio_tiempo = time.time()
    encontrada = False

    for i, password in enumerate(passwords, 1):
        # Mostrar progreso cada 10 intentos o si es el último
        if i % 10 == 0 or i == total:
            utils.mostrar_progreso(i, total, password, inicio_tiempo)

        # Probar contraseña
        if probar_func(archivo, password):
            encontrada = True
            break

    print()  # Salto de línea después del progreso

    if encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}✓ CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Contraseña: {utils.BOLD}{password}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f} segundos{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {i}{utils.RESET}")
    else:
        print(f"\n{utils.RED}✗ No se encontró la contraseña en la wordlist{utils.RESET}")

def fuerza_bruta_numeros(archivo, tipo, digitos=4):
    """Ataque de fuerza bruta con números de N dígitos"""

    print(f"\n{utils.YELLOW}Iniciando fuerza bruta numérica ({digitos} dígitos)...{utils.RESET}")
    print(f"{utils.CYAN}Combinaciones posibles: {10**digitos}{utils.RESET}\n")

    probar_func = probar_password_zip if tipo == "ZIP" else probar_password_rar

    total = 10**digitos
    inicio_tiempo = time.time()
    encontrada = False

    for i in range(total):
        password = str(i).zfill(digitos)

        # Mostrar progreso cada 100 intentos
        if i % 100 == 0 or i == total-1:
            utils.mostrar_progreso(i+1, total, password, inicio_tiempo)

        if probar_func(archivo, password):
            encontrada = True
            break

    print()  # Salto de línea

    if encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}✓ CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Contraseña: {utils.BOLD}{password}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f} segundos{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {i+1}{utils.RESET}")
    else:
        print(f"\n{utils.RED}✗ No se encontró la contraseña{utils.RESET}")

def fuerza_bruta_completa(archivo, tipo):
    """Ataque de fuerza bruta con letras minúsculas y números"""

    print(f"\n{utils.RED}{utils.BOLD}⚠ ADVERTENCIA: Fuerza bruta completa MUY LENTA ⚠{utils.RESET}")
    print(f"{utils.YELLOW}Esto puede tomar horas/días dependiendo de la longitud{utils.RESET}")

    longitud = input(utils.GREEN + "Longitud máxima a probar (recomendado 4-5): " + utils.RESET)
    try:
        longitud = int(longitud)
    except:
        print(utils.RED + "Longitud no válida. Usando 4." + utils.RESET)
        longitud = 4

    caracteres = 'abcdefghijklmnopqrstuvwxyz0123456789'
    print(f"{utils.CYAN}Caracteres: {caracteres} ({len(caracteres)} posibles){utils.RESET}")

    probar_func = probar_password_zip if tipo == "ZIP" else probar_password_rar

    inicio_tiempo = time.time()
    encontrada = False
    total_combinaciones = sum(len(caracteres)**i for i in range(1, longitud+1))

    print(f"{utils.YELLOW}Combinaciones totales: {total_combinaciones}{utils.RESET}\n")

    intentos = 0
    for l in range(1, longitud+1):
        for combo in itertools.product(caracteres, repeat=l):
            password = ''.join(combo)
            intentos += 1

            # Mostrar progreso cada 100 intentos
            if intentos % 100 == 0:
                utils.mostrar_progreso(intentos, total_combinaciones, password, inicio_tiempo)

            if probar_func(archivo, password):
                encontrada = True
                break
        if encontrada:
            break

    print()  # Salto de línea

    if encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}✓ CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Contraseña: {utils.BOLD}{password}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f} segundos{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {intentos}{utils.RESET}")
    else:
        print(f"\n{utils.RED}✗ No se encontró la contraseña{utils.RESET}")