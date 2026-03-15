#!/usr/bin/env python3
# install_deps.py - Instalador automático de dependencias

import subprocess
import sys
import os

# Añadir el directorio actual al path para importar modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Definir colores básicos POR SI ACASO (siempre deben existir)
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"  # ¡Este es el que faltaba!
BOLD = "\033[1m"

# Intentar importar desde modules (si existe)
try:
    from modules.utils import instalar_unrar_automatico
    # Si la importación funciona, usaremos sus colores, pero igual mantenemos los nuestros como fallback
except ImportError:
    print(f"{YELLOW}⚠️  Módulo utils no encontrado, usando colores básicos{RESET}")

    # Versión simple de la función si no existe
    def instalar_unrar_automatico():
        """Versión simple si no se puede importar"""
        print(f"{YELLOW}Usando instalador básico...{RESET}")

        if sys.platform.startswith('win'):
            import urllib.request
            import os

            tools_dir = os.path.join(os.getcwd(), 'tools')
            os.makedirs(tools_dir, exist_ok=True)
            destino = os.path.join(tools_dir, 'unrar.exe')

            print(f"{CYAN}Descargando desde https://www.rarlab.com/rar/unrarw64.exe...{RESET}")
            urllib.request.urlretrieve("https://www.rarlab.com/rar/unrarw64.exe", destino)
            print(f"{GREEN}✅ UnRAR instalado en: {destino}{RESET}")
            return True
        return False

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
            if instalar_unrar_automatico():
                print(f"\n{GREEN}✅ UnRAR configurado correctamente{RESET}")
            else:
                print(f"\n{RED}❌ Error en la instalación de UnRAR{RESET}")

    elif sys.platform.startswith('linux'):
        print("\n🐧 Instalando unrar para Linux...")
        try:
            subprocess.run(['sudo', 'apt', 'install', '-y', 'unrar'], check=True)
            print(f"\n{GREEN}✅ UnRAR instalado{RESET}")
        except:
            print(f"\n{RED}❌ Error instalando unrar{RESET}")

    elif sys.platform.startswith('darwin'):
        print("\n🍺 Instalando unrar para MacOS...")
        try:
            subprocess.run(['brew', 'install', 'unrar'], check=True)
            print(f"\n{GREEN}✅ UnRAR instalado{RESET}")
        except:
            print(f"\n{RED}❌ Error instalando unrar. ¿Tienes Homebrew?{RESET}")

    print("\n" + "="*60)
    print("✅ INSTALACIÓN COMPLETADA")
    print("   Ejecuta: python crackfile.py")
    print("="*60)

if __name__ == "__main__":
    main()