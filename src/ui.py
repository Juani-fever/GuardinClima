"""Funciones de entrada/salida y presentación en consola."""

import sys

from src.config import (
    APP_NOMBRE,
    HISTORIAL_CSV,
    INTEGRANTES,
    NOMBRE_GRUPO,
    USUARIOS_CSV,
    estado_configuracion_apis,
)
from src.security import ejemplo_hash_con_sal

try:
    from colorama import Fore, Style, init as colorama_init

    colorama_init(autoreset=True)
except Exception:
    class _SinColor:
        CYAN = GREEN = RED = YELLOW = WHITE = ""
        BRIGHT = RESET_ALL = ""

    Fore = _SinColor()
    Style = _SinColor()


def configurar_consola():
    """Configura UTF-8 en stdout/stderr cuando la terminal lo permite."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def imprimir_titulo(titulo, subtitulo=""):
    linea = "=" * 60
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{linea}")
    print(f"  {titulo}")
    if subtitulo:
        print(f"  {Style.RESET_ALL}{subtitulo}")
    print(f"{Fore.CYAN}{Style.BRIGHT}{linea}{Style.RESET_ALL}")


def imprimir_ok(mensaje):
    print(f"{Fore.GREEN}[OK] {mensaje}{Style.RESET_ALL}")


def imprimir_error(mensaje):
    print(f"{Fore.RED}[ERROR] {mensaje}{Style.RESET_ALL}")


def imprimir_aviso(mensaje):
    print(f"{Fore.YELLOW}[AVISO] {mensaje}{Style.RESET_ALL}")


def pausar():
    try:
        input("\nPresioná Enter para continuar...")
    except EOFError:
        pass


def pedir_texto(etiqueta, quitar_espacios=True):
    """Pide un texto por consola evitando que se envíe vacío."""
    while True:
        valor = input(f"{etiqueta}: ")
        if quitar_espacios:
            valor = valor.strip()
        if valor != "":
            return valor
        imprimir_aviso("Este campo no puede quedar vacío.")


def pedir_opcion(opciones_validas, etiqueta="Elegí una opción"):
    """Pide una opción válida dentro de la lista indicada."""
    validas = {op.strip() for op in opciones_validas}
    while True:
        eleccion = input(f"\n{etiqueta} ({'/'.join(opciones_validas)}): ").strip()
        if eleccion in validas:
            return eleccion
        imprimir_aviso(f"Opción inválida. Elegí entre: {', '.join(opciones_validas)}.")


def mostrar_clima(datos):
    """Muestra los datos actuales del clima de una ciudad."""
    ciudad = datos.get("ciudad", "-")
    pais = datos.get("pais", "")
    titulo = f"{ciudad}, {pais}" if pais else ciudad

    print(f"\n--- Clima actual en {titulo} ---")
    print(f"  Fecha y hora      : {datos.get('fecha_hora', '-')}")
    print(f"  Temperatura       : {datos.get('temperatura_c', '-')} °C")
    print(f"  Sensación térmica : {datos.get('sensacion_termica_c', '-')} °C")
    print(f"  Condición         : {datos.get('condicion_clima', '-')}")
    print(f"  Humedad           : {datos.get('humedad_porcentaje', '-')} %")
    print(f"  Viento            : {datos.get('viento_kmh', '-')} km/h")
    print("-" * 40)


def mostrar_historial(registros, ciudad):
    """Imprime las consultas guardadas del usuario para una ciudad."""
    imprimir_titulo(f"Historial personal - {ciudad}")
    if not registros:
        print("No se encontraron consultas tuyas para esa ciudad.")
        return

    print(f"{'Fecha':<12} {'Hora':<10} {'Temp(°C)':>9} {'Hum(%)':>8} {'Viento':>10}  {'Condición'}")
    print("-" * 72)
    for reg in registros:
        partes = str(reg["Fecha_Hora"]).split(" ")
        fecha = partes[0]
        hora = partes[1] if len(partes) > 1 else "-"
        print(
            f"{fecha:<12} {hora:<10} {reg['Temperatura_C']:>9.1f} "
            f"{reg['Humedad_Porcentaje']:>7.0f}% {reg['Viento_kmh']:>6.1f} km/h  {reg['Condicion_Clima']}"
        )


def mostrar_estadisticas(stats, ruta_csv):
    """Muestra las estadísticas globales calculadas a partir de historial_global.csv."""
    imprimir_titulo("Estadísticas globales de uso")
    if stats["total_consultas"] == 0:
        print("Todavía no hay consultas registradas en historial_global.csv.")
        return

    top = ", ".join(stats["ciudades_mas_consultadas"])
    print(f"  Ciudad más consultada       : {top} ({stats['max_consultas_ciudad']} consultas)")
    print(f"  Número total de consultas   : {stats['total_consultas']}")
    print(f"  Temperatura promedio global : {stats['temperatura_promedio']} °C")
    print(f"  Humedad promedio            : {stats['humedad_promedio']} %")
    print(f"  Viento promedio             : {stats['viento_promedio']} km/h")

    r_min = stats["registro_temp_min"]
    r_max = stats["registro_temp_max"]
    print(f"  Mínima registrada           : {r_min['temperatura_c']} °C ({r_min['ciudad']} - {r_min['fecha_hora']})")
    print(f"  Máxima registrada           : {r_max['temperatura_c']} °C ({r_max['ciudad']} - {r_max['fecha_hora']})")

    print("\nConsultas por ciudad:")
    for item in stats["consultas_por_ciudad"]:
        print(f"  - {item['ciudad']:<18} {item['consultas']:>3} ({item['porcentaje']}%)")

    print("\nCondiciones climáticas:")
    for item in stats["distribucion_condiciones"]:
        print(f"  - {item['condicion']:<20} {item['cantidad']:>3} ({item['porcentaje']}%)")

    print(f"\nArchivo CSV actualizado: {ruta_csv}")


def mostrar_consejo_ia(datos_clima, consejo):
    """Muestra en pantalla el consejo de vestimenta generado por Gemini."""
    ciudad = datos_clima.get("ciudad") or datos_clima.get("Ciudad") or "-"
    temp = datos_clima.get("temperatura_c")
    if temp is None:
        temp = datos_clima.get("Temperatura_C", "-")
    cond = datos_clima.get("condicion_clima") or datos_clima.get("Condicion_Clima") or "-"

    imprimir_titulo(f"Consejo IA - {ciudad}", f"{temp} °C | {cond}")
    print(consejo)


def mostrar_acerca_de():
    """Explica el uso, funcionamiento interno, hashing real y equipo del proyecto."""
    apis = estado_configuracion_apis()
    demo = ejemplo_hash_con_sal("MiClaveSegura!2026")

    imprimir_titulo(f"Acerca de {APP_NOMBRE}")
    print("GuardianClima ITBA es una aplicación de consola en Python para consultar")
    print("el clima, validar contraseñas seguras, analizar el historial de uso y")
    print("obtener consejos de vestimenta con IA.\n")

    print("Uso de los menús:")
    print("  Menú de Acceso:")
    print("    1. Iniciar sesión: verifica usuario y clave en usuarios_simulados.csv.")
    print("    2. Registrar usuario: valida 5 reglas de clave, sugiere mejoras y hace auto-login.")
    print("    3. Salir: termina el programa.")
    print("  Menú Principal:")
    print("    1. Consultar clima: consulta OpenWeatherMap y guarda en historial_global.csv.")
    print("    2. Mi historial: filtra historial_global.csv por tu usuario y una ciudad.")
    print("    3. Estadísticas globales: calcula promedios, ciudad más buscada y totales.")
    print("    4. Consejo IA: envía el clima a Google Gemini y sugiere qué ropa usar.")
    print("    5. Acerca de...: muestra esta explicación y los integrantes.")
    print("    6. Cerrar sesión: vuelve al Menú de Acceso.\n")

    print("Cómo funciona por dentro:")
    print("  - Modularización: código separado en config, security, storage, weather_api,")
    print("    ai_advisor, analytics, ui y main.")
    print("  - Datos y gráficos: las consultas quedan en historial_global.csv y se")
    print("    grafican en Excel (barras, líneas y torta).")
    print("  - Conectividad e IA: peticiones HTTPS a OpenWeatherMap y Google Gemini")
    print("    usando claves guardadas en .env (nunca en el código).\n")

    print("Aclaración de seguridad (Simulación vs. Producción):")
    print(f"  En este ejercicio, {USUARIOS_CSV.name} guarda las contraseñas en texto")
    print("  plano únicamente para simplificar la simulación. En sistemas reales eso es")
    print("  inseguro: se debe aplicar HASHING irreversible con un SALT único por usuario")
    print("  (por ejemplo PBKDF2-HMAC-SHA256, bcrypt o Argon2).")
    print("  Ejemplo real de hashing generado sobre 'MiClaveSegura!2026':")
    print(f"    Algoritmo : {demo['algoritmo']} ({demo['iteraciones']:,} iteraciones)")
    print(f"    Salt      : {demo['salt']}")
    print(f"    Hash      : {demo['hash'][:44]}...\n")

    print("Estado de configuración local (.env):")
    print(f"  OpenWeatherMap : {'Configurada' if apis['openweathermap'] else 'Falta configurar'}")
    print(f"  Google Gemini  : {'Configurada' if apis['gemini'] else 'Falta configurar'}\n")

    print(f"Grupo: {NOMBRE_GRUPO}")
    print("Integrantes:")
    for nombre in INTEGRANTES:
        print(f"  - {nombre}")
