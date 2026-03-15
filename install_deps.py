#!/usr/bin/env python3
# install_deps.py - Instalador automático de dependencias

import subprocess
import sys
import os

def instalar_pip_packages():
    """Instala paquetes de Python necesarios"""
    packages = ['pyzipper', 'rarfile']

    print("📦 Instalando paquetes Python...")
    for package in packages:
        print(f"  Instalando {package}...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', package], check=True)

    print("✅ Paquetes Python instalados")

def main():
    print("="*60)
    print("  INSTALADOR DE DEPENDENCIAS PARA CRACKFILE")
    print("="*60)

    # Instalar paquetes Python
    instalar_pip_packages()

    # Preguntar por unrar
    print("\n🔧 Configurando soporte para archivos RAR...")

    if sys.platform.startswith('win'):
        print("\n📥 Para Windows, necesitas descargar UnRAR.exe")
        print("   Opción 1: Descargar automáticamente (recomendado)")
        print("   Opción 2: Descargar manualmente desde https://www.rarlab.com/rar_add.htm")

        opcion = input("\n¿Descargar automáticamente? (s/n): ")

        if opcion.lower() == 's':
            from modules.utils import instalar_unrar_automatico
            instalar_unrar_automatico()

    elif sys.platform.startswith('linux'):
        print("\n🐧 Instalando unrar para Linux...")
        subprocess.run(['sudo', 'apt', 'install', '-y', 'unrar'], check=True)

    elif sys.platform.startswith('darwin'):
        print("\n🍺 Instalando unrar para MacOS...")
        subprocess.run(['brew', 'install', 'unrar'], check=True)

    print("\n" + "="*60)
    print("✅ INSTALACIÓN COMPLETADA")
    print("   Ejecuta: python crackfile.py")
    print("="*60)

if __name__ == "__main__":
    main()