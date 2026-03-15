#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import itertools
import subprocess
import concurrent.futures
import multiprocessing
import threading
from . import utils

# ============================================================
# VARIABLES GLOBALES
# ============================================================
encontrada = threading.Event()
password_encontrada = None
lock = threading.Lock()

# ============================================================
# BUSCAR UNRAR
# ============================================================
def find_unrar():
    """Busca unrar.exe"""
    posibles = [
        os.path.join(os.getcwd(), 'tools', 'unrar.exe'),
        os.path.join(os.getcwd(), 'unrar.exe'),
        'unrar.exe',
        'C:\\Program Files\\WinRAR\\UnRAR.exe',
        'C:\\Program Files (x86)\\WinRAR\\UnRAR.exe',
    ]

    for p in posibles:
        if os.path.exists(p):
            return p
    return None

# ============================================================
# PROBAR RAR - VERSIÓN CORREGIDA
# ============================================================
def probar_password_rar(archivo, password):
    """Prueba una contraseña en un archivo RAR"""
    try:
        unrar_path = find_unrar()
        if not unrar_path:
            return False

        cmd = [unrar_path, 'l', '-p' + password, archivo]

        # AUMENTAR TIMEOUT - 1 segundo es muy poco!
        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=3,  # Cambiado de 1 a 3 segundos
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )

        # DEBUG solo para kk
        if password == "kk":
            print(f"\n{utils.YELLOW}🔍 DEBUG - Probando 'kk'...{utils.RESET}")
            print(f"  Return code: {result.returncode}")
            print(f"  stdout: {result.stdout[:200]}")
            print(f"  stderr: {result.stderr[:200]}")

        return result.returncode == 0

    except subprocess.TimeoutExpired:
        if password == "kk":
            print(f"\n{utils.RED}🔍 DEBUG - Timeout con 'kk'{utils.RESET}")
        return False
    except Exception as e:
        if password == "kk":
            print(f"\n{utils.RED}🔍 DEBUG - Error con 'kk': {e}{utils.RESET}")
        return False

# ============================================================
# PROBAR ZIP
# ============================================================
def probar_password_zip(archivo, password):
    """Prueba una contraseña en un archivo ZIP"""
    try:
        import pyzipper
        with pyzipper.AESZipFile(archivo) as zf:
            zf.namelist()
        return True
    except:
        return False

# ============================================================
# TRABAJADOR
# ============================================================
def worker_batch(archivo, passwords_batch, tipo):
    """Prueba un lote de passwords"""
    global encontrada, password_encontrada

    for password in passwords_batch:
        if encontrada.is_set():
            return None

        if password in ["kk", "1234", "admin"]:
            print(f"\n{utils.MAGENTA}🎯 Probando específica: '{password}'{utils.RESET}")

        if tipo == "ZIP":
            resultado = probar_password_zip(archivo, password)
        else:
            resultado = probar_password_rar(archivo, password)

        if resultado:
            print(f"\n{utils.GREEN}{utils.BOLD}🔥 ¡ENCONTRADA! {password}{utils.RESET}")
            with lock:
                password_encontrada = password
                encontrada.set()
            return password

    return None

# ============================================================
# GENERADOR DE PASSWORDS
# ============================================================
def generar_passwords(max_length=10):
    """Genera passwords"""
    caracteres = 'abcdefghijklmnopqrstuvwxyz0123456789'

    comunes = ['', '123', '1234', '12345', 'admin', 'password', 'qwerty', 'kk']
    for p in comunes:
        yield p

    for length in range(1, max_length + 1):
        for combo in itertools.product(caracteres, repeat=length):
            yield ''.join(combo)

# ============================================================
# FUERZA BRUTA - VERSIÓN CORREGIDA (SIN ANIDAR)
# ============================================================
def fuerza_bruta_completa(archivo, tipo, max_length=10):
    """Versión CORREGIDA que SÍ funciona"""

    global encontrada, password_encontrada
    encontrada.clear()
    password_encontrada = None

    print(f"\n{utils.RED}{utils.BOLD}🔥 MODO DEBUG ACTIVADO 🔥{utils.RESET}")

    # Probar "kk" manualmente
    print(f"{utils.YELLOW}🔍 Prueba manual de 'kk'...{utils.RESET}")
    if tipo == "RAR":
        if probar_password_rar(archivo, "kk"):
            print(f"{utils.GREEN}✅ 'kk' funciona en prueba manual{utils.RESET}")
        else:
            print(f"{utils.RED}❌ 'kk' NO funciona en prueba manual{utils.RESET}")

    # Configuración
    num_workers = max(1, multiprocessing.cpu_count() - 1)
    batch_size = 500

    print(f"{utils.YELLOW}Usando {num_workers} workers con batches de {batch_size}{utils.RESET}")

    inicio_tiempo = time.time()
    total_probadas = 0
    password_gen = generar_passwords(max_length)

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = []

        while not encontrada.is_set():
            batch = []
            for _ in range(batch_size):
                try:
                    batch.append(next(password_gen))
                except StopIteration:
                    break

            if not batch:
                break

            future = executor.submit(worker_batch, archivo, batch, tipo)
            futures.append(future)

            total_probadas += len(batch)

            elapsed = time.time() - inicio_tiempo
            if int(elapsed) > 0:
                rate = total_probadas / elapsed
                print(f"\r{utils.CYAN}⚡ Probadas: {total_probadas} | "
                      f"Velocidad: {rate:.0f} p/s | "
                      f"Tiempo: {elapsed:.0f}s{utils.RESET}", end='')

            futures = [f for f in futures if not f.done()]

            for f in futures:
                if f.done() and f.result():
                    encontrada.set()
                    password_encontrada = f.result()
                    break

    print()

    if password_encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}🎯 CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Password: {password_encontrada}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f}s{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {total_probadas}{utils.RESET}")
        print(f"{utils.CYAN}Velocidad: {total_probadas/tiempo_total:.0f} p/s{utils.RESET}")
    else:
        print(f"\n{utils.RED}❌ No se encontró{utils.RESET}")