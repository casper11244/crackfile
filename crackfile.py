#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
from modules import cracker, utils

def mostrar_logo():
    """Muestra el logo del programa"""
    logo = """
    ╔══════════════════════════════════════╗
    ║     ██████╗██████╗ █████╗  █████╗  ║
    ║    ██╔════╝██╔══██╗██╔══██╗██╔══██╗ ║
    ║    ██║     ██████╔╝███████║███████║ ║
    ║    ██║     ██╔══██╗██╔══██║██╔══██║ ║
    ║    ╚██████╗██║  ██║██║  ██║██║  ██║ ║
    ║     ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝ ║
    ║           File Password Cracker      ║
    ╚══════════════════════════════════════╝
    """
    print(utils.CYAN + logo + utils.RESET)
    print(utils.YELLOW + "Bienvenido a CrackFile - Recuperador de Contraseñas" + utils.RESET)
    print(utils.YELLOW + "="*60 + utils.RESET + "\n")

def main():
    """Función principal del programa"""
    # Limpiar pantalla
    os.system('cls' if os.name == 'nt' else 'clear')

    # Mostrar logo
    mostrar_logo()

    # Preguntar qué quiere hacer el usuario
    print(utils.BLUE + "¿Qué tipo de archivo deseas crackear?" + utils.RESET)
    print("1. Archivo ZIP")
    print("2. Archivo RAR")
    print("3. Salir")

    opcion = input(utils.GREEN + "\nSelecciona una opción (1-3): " + utils.RESET)

    if opcion == "3":
        print(utils.RED + "Saliendo... ¡Hasta luego!" + utils.RESET)
        sys.exit(0)

    if opcion not in ["1", "2"]:
        print(utils.RED + "Opción no válida. Saliendo..." + utils.RESET)
        sys.exit(1)

    tipo = "ZIP" if opcion == "1" else "RAR"

    # Pedir la ruta del archivo
    print(f"\n{utils.BLUE}Introduce la ruta del archivo {tipo}:{utils.RESET}")
    ruta_archivo = input(utils.GREEN + "Ruta: " + utils.RESET).strip('"').strip("'")

    # Verificar que el archivo existe
    if not os.path.exists(ruta_archivo):
        print(utils.RED + f"Error: El archivo '{ruta_archivo}' no existe." + utils.RESET)
        sys.exit(1)

    # Verificar extensión
    extension = os.path.splitext(ruta_archivo)[1].lower()
    if (tipo == "ZIP" and extension != ".zip") or (tipo == "RAR" and extension != ".rar"):
        print(utils.RED + f"Error: El archivo no parece ser un {tipo} válido." + utils.RESET)
        sys.exit(1)

    # Preguntar método de ataque
    print(f"\n{utils.BLUE}Método de ataque:{utils.RESET}")
    print("1. Ataque de diccionario (wordlist)")
    print("2. Ataque de fuerza bruta (números 4 dígitos) - RÁPIDO")
    print("3. Ataque de fuerza bruta (completo) - MUY LENTO")

    metodo = input(utils.GREEN + "Selecciona método (1-3): " + utils.RESET)

    if metodo not in ["1", "2", "3"]:
        print(utils.RED + "Opción no válida. Usando método 1 por defecto." + utils.RESET)
        metodo = "1"

    # Configurar wordlist
    wordlist_path = "wordlists/small.txt"
    if metodo == "1":
        print(f"\n{utils.BLUE}Wordlist a utilizar:{utils.RESET}")
        print("1. Usar wordlist por defecto (small.txt - 1000 contraseñas comunes)")
        print("2. Especificar mi propia wordlist")

        opcion_wordlist = input(utils.GREEN + "Selecciona (1-2): " + utils.RESET)

        if opcion_wordlist == "2":
            wordlist_path = input(utils.GREEN + "Ruta de tu wordlist: " + utils.RESET).strip('"').strip("'")
            if not os.path.exists(wordlist_path):
                print(utils.RED + f"Error: No se encuentra la wordlist. Usando por defecto." + utils.RESET)
                wordlist_path = "wordlists/small.txt"

    print(f"\n{utils.YELLOW}Iniciando ataque...{utils.RESET}")
    time.sleep(1)

    # Ejecutar el cracker
    if metodo == "1":
        cracker.ataque_diccionario(ruta_archivo, tipo, wordlist_path)
    elif metodo == "2":
        cracker.fuerza_bruta_numeros(ruta_archivo, tipo, 4)
    else:
        cracker.fuerza_bruta_completa(ruta_archivo, tipo, max_length=10)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{utils.RED}¡Ataque interrumpido por el usuario!{utils.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{utils.RED}Error inesperado: {e}{utils.RESET}")
        sys.exit(1)