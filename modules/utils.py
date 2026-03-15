#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Colores para la consola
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

    print(f"\r{BLUE}Progreso: |{barra}| {porcentaje:.1f}% {RESET}", end="")
    print(f" {GREEN}[{actual}/{total}]{RESET} ", end="")
    print(f"{YELLOW}Vel: {velocidad:.1f} p/s Rest: {tiempo_restante:.0f}s{RESET}", end="")
    print(f" {CYAN}Probando: {password_actual[:20]}{'...' if len(password_actual) > 20 else ''}{RESET}", end="")