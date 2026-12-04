"""Programa principal de consola GuardianClima ITBA."""

from src.ai_advisor import obtener_consejo_vestimenta
from src.analytics import (
    calcular_estadisticas_globales,
    filtrar_historial_personal,
    listar_ciudades_usuario,
)
from src.config import APP_NOMBRE, HISTORIAL_CSV, MAX_INTENTOS_LOGIN, USUARIOS_CSV
from src.security import (
    generar_sugerencia_contrasena,
    validar_contrasena,
    validar_nombre_usuario,
)
from src.storage import (
    COLUMNAS_HISTORIAL,
    COLUMNAS_USUARIOS,
    asegurar_archivo_csv,
    autenticar_usuario,
    guardar_consulta_clima,
    leer_historial,
    registrar_usuario,
    usuario_existe,
)
from src.ui import (
    configurar_consola,
    imprimir_aviso,
    imprimir_error,
    imprimir_ok,
    imprimir_titulo,
    mostrar_acerca_de,
    mostrar_clima,
    mostrar_consejo_ia,
    mostrar_estadisticas,
    mostrar_historial,
    pausar,
    pedir_opcion,
    pedir_texto,
)
from src.weather_api import obtener_clima_actual


def iniciar_sesion(ruta_usuarios=USUARIOS_CSV):
    imprimir_titulo("Iniciar sesión")
    intentos = 0

    while intentos < MAX_INTENTOS_LOGIN:
        username = pedir_texto("Usuario")
        password = pedir_texto("Contraseña", quitar_espacios=False)

        ok, usuario_valido = autenticar_usuario(username, password, ruta=ruta_usuarios)
        if ok and usuario_valido:
            imprimir_ok(f"Bienvenido/a, {usuario_valido}.")
            return usuario_valido

        intentos += 1
        restantes = MAX_INTENTOS_LOGIN - intentos
        imprimir_error("Usuario o contraseña incorrectos.")

        if restantes == 0:
            imprimir_aviso("Alcanzaste el límite de intentos. Volviendo al Menú de Acceso.")
            return None

        print(f"Te quedan {restantes} intento(s).")
        print("  1. Reintentar")
        print("  2. Volver al Menú de Acceso")
        if pedir_opcion(["1", "2"]) == "2":
            return None

    return None


def registrar_nuevo_usuario(ruta_usuarios=USUARIOS_CSV):
    imprimir_titulo("Registrar nuevo usuario")

    while True:
        username = pedir_texto("Elegí un nombre de usuario (o 'volver' para salir)")
        if username.lower() == "volver":
            return None

        valido, motivo = validar_nombre_usuario(username)
        if not valido:
            imprimir_error(motivo)
            continue

        if usuario_existe(username, ruta=ruta_usuarios):
            imprimir_aviso(f"El usuario '{username}' ya existe. Elegí otro.")
            continue
        break

    print("\nCriterios para la contraseña:")
    print("  - Al menos 8 caracteres (recomendado 12 o más)")
    print("  - Mayúscula, minúscula, número y un símbolo especial (!@#$%...)")
    print("  - Sin espacios ni comas, distinta del usuario y no predecible\n")

    password_final = None
    while password_final is None:
        intento = pedir_texto("Ingresá tu contraseña", quitar_espacios=False)
        evaluacion = validar_contrasena(intento, username=username)

        if evaluacion["valida"]:
            imprimir_ok(evaluacion["mensaje"])
            password_final = intento
            break

        imprimir_error(evaluacion["mensaje"])
        print("\nOpciones:")
        print("  1. Escribir otra contraseña")
        print("  2. Generar una contraseña sugerida segura")
        print("  3. Volver al Menú de Acceso")
        accion = pedir_opcion(["1", "2", "3"])

        if accion == "3":
            return None
        if accion == "2":
            sugerida = generar_sugerencia_contrasena(12, username=username)
            print(f"\nContraseña sugerida: {sugerida}")
            print("  1. Usar esta contraseña")
            print("  2. Escribir una propia")
            if pedir_opcion(["1", "2"]) == "1":
                password_final = sugerida
                imprimir_ok("Contraseña sugerida aceptada.")

    ok, msg = registrar_usuario(username, password_final, ruta=ruta_usuarios)
    if not ok:
        imprimir_error(msg)
        return None

    imprimir_ok(f"{msg} Entrando al menú principal...")
    return username.strip()


def consultar_y_guardar_clima(usuario_actual, ruta_historial=HISTORIAL_CSV):
    imprimir_titulo("Consultar clima actual")
    ciudad = pedir_texto("Ingresá una ciudad (ej. Buenos Aires)")

    datos, error = obtener_clima_actual(ciudad)
    if error or not datos:
        imprimir_error(error or "No se pudo obtener el clima.")
        return None

    mostrar_clima(datos)

    registro = {
        "NombreDeUsuario": usuario_actual,
        "Ciudad": datos["ciudad"],
        "Fecha_Hora": datos["fecha_hora"],
        "Temperatura_C": datos["temperatura_c"],
        "Condicion_Clima": datos["condicion_clima"],
        "Humedad_Porcentaje": datos["humedad_porcentaje"],
        "Viento_kmh": datos["viento_kmh"],
    }
    guardado, msg = guardar_consulta_clima(registro, ruta=ruta_historial)
    if guardado:
        imprimir_ok(msg)
    else:
        imprimir_aviso(msg)

    return datos


def ver_historial_personal(usuario_actual, ruta_historial=HISTORIAL_CSV):
    historial = leer_historial(ruta=ruta_historial)
    ciudades = listar_ciudades_usuario(historial, usuario_actual)

    if not ciudades:
        imprimir_titulo("Mi historial personal")
        print("Todavía no hiciste ninguna consulta climática.")
        return

    print("\nCiudades consultadas por vos:", ", ".join(ciudades))
    ciudad = pedir_texto("Ingresá la ciudad que querés ver")
    registros = filtrar_historial_personal(historial, usuario_actual, ciudad)
    mostrar_historial(registros, ciudad.strip())


def ver_estadisticas_globales(ruta_historial=HISTORIAL_CSV):
    historial = leer_historial(ruta=ruta_historial)
    stats = calcular_estadisticas_globales(historial)
    mostrar_estadisticas(stats, ruta_historial)


def pedir_consejo_ia(usuario_actual, ultima_consulta, ruta_historial=HISTORIAL_CSV):
    imprimir_titulo("Consejo IA - ¿Cómo me visto hoy?")

    historial = leer_historial(ruta=ruta_historial)
    historial_usuario = [
        r for r in historial if str(r.get("NombreDeUsuario", "")).strip().lower() == usuario_actual.lower()
    ]

    referencia = ultima_consulta or (historial_usuario[-1] if historial_usuario else None)
    datos_elegidos = None

    if referencia is not None:
        ciudad_ref = referencia.get("ciudad") or referencia.get("Ciudad")
        temp_ref = referencia.get("temperatura_c")
        if temp_ref is None:
            temp_ref = referencia.get("Temperatura_C")

        print(f"  1. Usar última consulta ({ciudad_ref}, {temp_ref} °C)")
        print("  2. Elegir una consulta de mi historial")
        print("  3. Consultar otra ciudad ahora")
        print("  4. Volver")
        opcion = pedir_opcion(["1", "2", "3", "4"])

        if opcion == "4":
            return ultima_consulta
        if opcion == "1":
            datos_elegidos = referencia
        elif opcion == "2":
            if not historial_usuario:
                imprimir_aviso("No tenés consultas guardadas en el archivo CSV todavía.")
                return ultima_consulta
            ultimas = list(reversed(historial_usuario[-8:]))
            print("\nTus últimas consultas:")
            for i, reg in enumerate(ultimas, start=1):
                print(f"  {i}. {reg['Ciudad']} | {reg['Fecha_Hora']} | {reg['Temperatura_C']} °C | {reg['Condicion_Clima']}")
            print("  0. Volver")
            elegida = int(pedir_opcion(["0"] + [str(i) for i in range(1, len(ultimas) + 1)], "Número de consulta"))
            if elegida == 0:
                return ultima_consulta
            datos_elegidos = ultimas[elegida - 1]
        elif opcion == "3":
            nueva = consultar_y_guardar_clima(usuario_actual, ruta_historial=ruta_historial)
            if nueva is None:
                return ultima_consulta
            ultima_consulta = nueva
            datos_elegidos = nueva
    else:
        print("No tenés consultas previas.")
        print("  1. Consultar el clima de una ciudad ahora")
        print("  2. Volver")
        if pedir_opcion(["1", "2"]) == "2":
            return ultima_consulta
        nueva = consultar_y_guardar_clima(usuario_actual, ruta_historial=ruta_historial)
        if nueva is None:
            return ultima_consulta
        ultima_consulta = nueva
        datos_elegidos = nueva

    if datos_elegidos is not None:
        print("\nConsultando a la IA...")
        consejo, error_ia = obtener_consejo_vestimenta(datos_elegidos)
        if consejo:
            mostrar_consejo_ia(datos_elegidos, consejo)
        else:
            imprimir_error(error_ia or "No se pudo generar el consejo con IA en este momento.")

    return ultima_consulta


def menu_principal(usuario_actual, ruta_historial=HISTORIAL_CSV):
    ultima_consulta = None

    while True:
        imprimir_titulo(f"{APP_NOMBRE} - Menú Principal", f"Usuario: {usuario_actual}")
        print("  1. Consultar clima actual y guardar en historial global")
        print("  2. Ver mi historial personal de consultas por ciudad")
        print("  3. Estadísticas globales de uso y exportar historial completo")
        print("  4. Consejo IA - ¿Cómo me visto hoy?")
        print("  5. Acerca de...")
        print("  6. Cerrar sesión")

        opcion = pedir_opcion(["1", "2", "3", "4", "5", "6"])

        if opcion == "1":
            nueva = consultar_y_guardar_clima(usuario_actual, ruta_historial=ruta_historial)
            if nueva is not None:
                ultima_consulta = nueva
            pausar()
        elif opcion == "2":
            ver_historial_personal(usuario_actual, ruta_historial=ruta_historial)
            pausar()
        elif opcion == "3":
            ver_estadisticas_globales(ruta_historial=ruta_historial)
            pausar()
        elif opcion == "4":
            ultima_consulta = pedir_consejo_ia(usuario_actual, ultima_consulta, ruta_historial=ruta_historial)
            pausar()
        elif opcion == "5":
            mostrar_acerca_de()
            pausar()
        elif opcion == "6":
            print(f"\nSesión de '{usuario_actual}' cerrada.")
            return


def ejecutar_aplicacion(ruta_usuarios=USUARIOS_CSV, ruta_historial=HISTORIAL_CSV):
    configurar_consola()
    asegurar_archivo_csv(ruta_usuarios, COLUMNAS_USUARIOS)
    asegurar_archivo_csv(ruta_historial, COLUMNAS_HISTORIAL)

    while True:
        imprimir_titulo(f"{APP_NOMBRE} - Menú de Acceso")
        print("  1. Iniciar sesión")
        print("  2. Registrar nuevo usuario")
        print("  3. Salir de la aplicación")

        opcion = pedir_opcion(["1", "2", "3"])

        if opcion == "1":
            usuario = iniciar_sesion(ruta_usuarios=ruta_usuarios)
            if usuario:
                menu_principal(usuario, ruta_historial=ruta_historial)
        elif opcion == "2":
            usuario = registrar_nuevo_usuario(ruta_usuarios=ruta_usuarios)
            if usuario:
                menu_principal(usuario, ruta_historial=ruta_historial)
        elif opcion == "3":
            print(f"\n¡Hasta luego! Gracias por usar {APP_NOMBRE}.")
            return


def main():
    try:
        ejecutar_aplicacion()
    except KeyboardInterrupt:
        print("\nEjecución interrumpida por el usuario. Saliendo...")


if __name__ == "__main__":
    main()
