import subprocess
import sys
import os

def instalar_unrar_automatico():
    """Intenta instalar unrar automáticamente según el SO"""
    sistema = sys.platform

    print(f"\n{utils.YELLOW}🔧 Instalando 'unrar' automáticamente...{utils.RESET}")

    try:
        if sistema.startswith('win'):
            # Windows: Descargar y extraer UnRAR.exe
            print(f"{utils.CYAN}📥 Descargando UnRAR para Windows...{utils.RESET}")
            import urllib.request
            import zipfile

            # URL oficial de UnRAR para Windows (extraída de la página)
            url = "https://www.rarlab.com/rar/unrarw64.exe"  # Versión 64 bits
            # Nota: En la página oficial también hay versión de 32 bits

            # Descargar a una carpeta temporal
            temp_dir = os.path.join(os.environ['TEMP'], 'unrar_install')
            os.makedirs(temp_dir, exist_ok=True)

            exe_path = os.path.join(temp_dir, 'unrar.exe')
            urllib.request.urlretrieve(url, exe_path)

            # Mover al directorio del programa o al PATH
            # Opción 1: Al directorio actual
            destino = os.path.join(os.getcwd(), 'unrar.exe')
            import shutil
            shutil.move(exe_path, destino)

            print(f"{utils.GREEN}✅ UnRAR instalado en: {destino}{utils.RESET}")
            return True

        elif sistema.startswith('linux'):
            # Linux: Usar gestor de paquetes
            print(f"{utils.CYAN}📦 Instalando unrar con apt...{utils.RESET}")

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

            print(f"{utils.GREEN}✅ UnRAR instalado correctamente{utils.RESET}")
            return True

        elif sistema.startswith('darwin'):
            # MacOS: Usar Homebrew
            print(f"{utils.CYAN}🍺 Instalando unrar con Homebrew...{utils.RESET}")

            # Verificar si brew está instalado
            brew_check = subprocess.run(['which', 'brew'], capture_output=True)
            if brew_check.returncode != 0:
                print(f"{utils.RED}❌ Homebrew no está instalado. Instálalo desde https://brew.sh{utils.RESET}")
                return False

            subprocess.run(['brew', 'install', 'unrar'], check=True)
            print(f"{utils.GREEN}✅ UnRAR instalado correctamente{utils.RESET}")
            return True

        else:
            print(f"{utils.RED}❌ Sistema operativo no soportado para instalación automática{utils.RESET}")
            return False

    except Exception as e:
        print(f"{utils.RED}❌ Error durante la instalación: {e}{utils.RESET}")
        print(f"{utils.YELLOW}Por favor, instala unrar manualmente desde: https://www.rarlab.com/rar_add.htm{utils.RESET}")
        return False

def verificar_unrar():
    """Verifica si unrar está disponible"""
    try:
        if sys.platform.startswith('win'):
            # En Windows, buscar en el directorio actual o en PATH
            import shutil
            return shutil.which('unrar.exe') is not None or os.path.exists('unrar.exe')
        else:
            # En Unix, usar which
            result = subprocess.run(['which', 'unrar'], capture_output=True)
            return result.returncode == 0
    except:
        return False