#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import itertools
import subprocess
import tempfile
import concurrent.futures
import multiprocessing
import threading
from . import utils

# ============================================================
# VARIABLES GLOBALES (seguras para Windows)
# ============================================================
encontrada = threading.Event()
password_encontrada = None
lock = threading.Lock()

# ============================================================
# BUSCAR UNRAR COMO HACKER
# ============================================================
def find_unrar():
    """Busca unrar.exe como perro hambriento"""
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
# PROBAR RAR - VERSIÓN OPTIMIZADA
# ============================================================
def probar_password_rar(archivo, password):
    """Prueba una contraseña en un archivo RAR"""
    try:
        unrar_path = find_unrar()
        if not unrar_path:
            return False

        cmd = [unrar_path, 'l', '-p' + password, archivo]

        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=1,  # Timeout de 1 segundo
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )

        return result.returncode == 0
    except:
        return False

# ============================================================
# PROBAR ZIP - VERSIÓN OPTIMIZADA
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
# TRABAJADOR - Prueba un lote de passwords
# ============================================================
def worker_batch(archivo, passwords_batch, tipo):
    """Prueba un lote de passwords y retorna la encontrada o None"""
    global encontrada, password_encontrada

    for password in passwords_batch:
        # Si ya encontramos, salimos
        if encontrada.is_set():
            return None

        # Probar password
        if tipo == "ZIP":
            resultado = probar_password_zip(archivo, password)
        else:
            resultado = probar_password_rar(archivo, password)

        if resultado:
            with lock:
                password_encontrada = password
                encontrada.set()
            return password

    return None

# ============================================================
# GENERADOR DE PASSWORDS
# ============================================================
def generar_passwords(max_length=10):
    """Genera passwords de forma eficiente"""
    caracteres = 'abcdefghijklmnopqrstuvwxyz0123456789'

    # Primero las más probables (optimización)
    comunes = ['', '123', '1234', '12345', 'admin', 'password', 'qwerty']
    for p in comunes:
        yield p

    # Luego todas las combinaciones
    for length in range(1, max_length + 1):
        for combo in itertools.product(caracteres, repeat=length):
            yield ''.join(combo)

# ============================================================
# FUERZA BRUTA - VERSIÓN QUE SÍ FUNCIONA EN WINDOWS
# ============================================================
def fuerza_bruta_completa(archivo, tipo, max_length=10):
    """Versión que SÍ jala en Windows"""

    global encontrada, password_encontrada
    encontrada.clear()
    password_encontrada = None

    print(f"\n{utils.RED}{utils.BOLD}🔥 MODO INSANO - OPTIMIZADO PARA WINDOWS 🔥{utils.RESET}")

    if tipo == "RAR" and not find_unrar():
        print(f"{utils.RED}❌ No hay unrar.exe{utils.RESET}")
        return

    # Configuración OPTIMIZADA
    num_workers = max(1, multiprocessing.cpu_count() - 1)  # Dejar 1 core libre
    batch_size = 500  # Lotes más grandes para menos overhead

    print(f"{utils.YELLOW}Usando {num_workers} workers con batches de {batch_size}{utils.RESET}")

    inicio_tiempo = time.time()
    total_probadas = 0
    password_gen = generar_passwords(max_length)

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = []

        # Llenar cola de trabajo
        while not encontrada.is_set():
            # Crear batch
            batch = []
            for _ in range(batch_size):
                try:
                    batch.append(next(password_gen))
                except StopIteration:
                    break

            if not batch:
                break

            # Enviar a worker
            future = executor.submit(worker_batch, archivo, batch, tipo)
            futures.append(future)

            total_probadas += len(batch)

            # Mostrar progreso CADA segundo
            elapsed = time.time() - inicio_tiempo
            if int(elapsed) > 0:
                rate = total_probadas / elapsed
                print(f"\r{utils.CYAN}⚡ Probadas: {total_probadas} | "
                      f"Velocidad: {rate:.0f} p/s | "
                      f"Tiempo: {elapsed:.0f}s{utils.RESET}", end='')

            # Limpiar futures completados
            futures = [f for f in futures if not f.done()]

            # Verificar resultados
            for f in futures:
                if f.done() and f.result():
                    encontrada.set()
                    password_encontrada = f.result()
                    break

    print()  # Nueva línea

    if password_encontrada:
        tiempo_total = time.time() - inicio_tiempo
        print(f"\n{utils.GREEN}{utils.BOLD}🎯 CONTRASEÑA ENCONTRADA!{utils.RESET}")
        print(f"{utils.YELLOW}Password: {password_encontrada}{utils.RESET}")
        print(f"{utils.CYAN}Tiempo: {tiempo_total:.2f}s{utils.RESET}")
        print(f"{utils.CYAN}Intentos: {total_probadas}{utils.RESET}")
        print(f"{utils.CYAN}Velocidad: {total_probadas/tiempo_total:.0f} p/s{utils.RESET}")
    else:
        print(f"\n{utils.RED}❌ No se encontró{utils.RESET}")