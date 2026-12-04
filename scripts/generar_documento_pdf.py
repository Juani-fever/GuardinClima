"""Genera el Documento del Proyecto en PDF con un diseño simple de informe universitario.

Uso:
    python scripts/generar_documento_pdf.py
"""

import sys
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROYECTO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROYECTO))

from src.config import APP_NOMBRE, INTEGRANTES, NOMBRE_GRUPO, PDF_DOCUMENTO_PATH

FONT_REGULAR = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_ITALIC = Path(r"C:\Windows\Fonts\ariali.ttf")


class InformePDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=20)
        self.set_margins(left=22, top=20, right=22)
        self.alias_nb_pages()
        self.add_font("ArialUni", "", str(FONT_REGULAR))
        self.add_font("ArialUni", "B", str(FONT_BOLD))
        self.add_font("ArialUni", "I", str(FONT_ITALIC))

    def footer(self):
        self.set_y(-14)
        self.set_font("ArialUni", "", 9)
        self.set_text_color(110, 110, 110)
        self.cell(0, 8, f"Página {self.page_no()} de {{nb}}", align="C")

    def seccion(self, titulo):
        if self.get_y() + 34 > self.page_break_trigger:
            self.add_page()
        self.ln(4)
        self.set_x(self.l_margin)
        self.set_font("ArialUni", "B", 12.5)
        self.set_text_color(20, 20, 20)
        self.cell(self.epw, 7, titulo, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(180, 180, 180)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(3)

    def subseccion(self, titulo):
        if self.get_y() + 24 > self.page_break_trigger:
            self.add_page()
        self.ln(1.5)
        self.set_x(self.l_margin)
        self.set_font("ArialUni", "B", 10.5)
        self.set_text_color(40, 40, 40)
        self.multi_cell(self.epw, 5.8, titulo, align="L")
        self.ln(1)

    def parrafo(self, texto):
        self.set_x(self.l_margin)
        self.set_font("ArialUni", "", 10.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(self.epw, 5.6, texto, align="L")
        self.ln(2.5)

    def vinetas(self, items):
        self.set_font("ArialUni", "", 10.2)
        self.set_text_color(30, 30, 30)
        for item in items:
            self.set_x(self.l_margin + 4)
            self.multi_cell(self.epw - 4, 5.4, f"- {item}", align="L")
            self.ln(1)
        self.ln(1.5)


def generar_documento_pdf(ruta_salida=PDF_DOCUMENTO_PATH):
    for ruta in (FONT_REGULAR, FONT_BOLD, FONT_ITALIC):
        if not ruta.exists():
            return False, f"No se encontró la fuente {ruta}."

    pdf = InformePDF()
    pdf.add_page()

    # Encabezado simple tipo trabajo práctico
    pdf.set_font("ArialUni", "B", 16)
    pdf.set_text_color(15, 15, 15)
    pdf.multi_cell(
        pdf.epw,
        8,
        f"Challenge Tecnológico Integrador: {APP_NOMBRE}",
        align="C",
    )
    pdf.set_font("ArialUni", "", 11.5)
    pdf.set_text_color(70, 70, 70)
    pdf.cell(pdf.epw, 6.5, "Documento del Proyecto", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    pdf.set_font("ArialUni", "", 10)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(
        pdf.epw,
        5.5,
        f"Grupo: {NOMBRE_GRUPO}\nIntegrantes: {', '.join(INTEGRANTES)}",
        align="C",
    )
    pdf.ln(3)
    pdf.set_draw_color(150, 150, 150)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(4)

    # 1. Introducción y objetivos
    pdf.seccion("1. Introducción y objetivos")
    pdf.parrafo(
        "Para el Challenge Tecnológico Integrador desarrollamos GuardianClima ITBA, una aplicación "
        "de consola en Python que une los contenidos que vimos durante el curso: programación, "
        "ciberseguridad, análisis de datos, inteligencia artificial y conectividad mediante APIs."
    )
    pdf.parrafo(
        "La idea del programa es que cualquier persona pueda registrarse creando una contraseña "
        "segura (con validaciones y ayuda si la clave inicial es débil) y, una vez adentro, "
        "consultar el clima actual de distintas ciudades, guardar todas las búsquedas en un historial "
        "compartido, ver estadísticas generales y pedirle a una IA consejos de vestimenta según el "
        "pronóstico del momento."
    )

    # 2. Diseño y arquitectura
    pdf.seccion("2. Diseño y arquitectura")
    pdf.parrafo(
        "Para no dejar todo el código mezclado en un único archivo largo, dividimos el proyecto en "
        "archivos chicos dentro de la carpeta src/, cada uno encargado de una parte concreta:"
    )
    pdf.vinetas(
        [
            "main.py: maneja el Menú de Acceso, el Menú Principal y el recorrido del usuario.",
            "src/config.py: guarda rutas de archivos, nombres del equipo y lee las claves desde .env.",
            "src/security.py: valida usuarios y contraseñas, genera claves seguras con secrets, "
            "evita fórmulas maliciosas en CSV y oculta las API keys en mensajes de error.",
            "src/storage.py: lee y escribe usuarios_simulados.csv e historial_global.csv.",
            "src/weather_api.py: hace las consultas a OpenWeatherMap y pasa el viento a km/h.",
            "src/ai_advisor.py: se conecta con Google Gemini para generar el consejo de vestimenta.",
            "src/analytics.py: calcula el historial por ciudad y las estadísticas globales.",
            "src/ui.py: muestra los menús, tablas y la sección Acerca de... en consola.",
            "scripts/generar_excel_graficos.py: arma el archivo Excel con los 3 gráficos pedidos.",
        ]
    )

    pdf.subseccion("Flujo de menús y datos")
    pdf.parrafo(
        "Al abrir el programa aparece el Menú de Acceso con tres opciones: iniciar sesión (con un "
        "máximo de 3 intentos), registrar un usuario nuevo (que pasa directamente al menú principal) "
        "o salir. Ya logueado, el Menú Principal permite consultar el clima en OpenWeatherMap y "
        "guardarlo automáticamente en historial_global.csv, filtrar el historial personal por ciudad, "
        "ver estadísticas globales, pedir un consejo de ropa a Gemini, entrar a Acerca de... o cerrar sesión."
    )
    pdf.parrafo(
        "Con el historial_global.csv que genera la app por código se alimenta el libro "
        "GuardianClima_Graficos.xlsx, donde quedan armados los gráficos de barras, líneas y torta."
    )

    # 3. Integración de los contenidos
    pdf.seccion("3. Integración de los contenidos de la materia")
    pdf.subseccion("Programación")
    pdf.parrafo(
        "Trabajamos con funciones simples, parámetros claros y manejo de excepciones (try/except) "
        "para que el programa no se cierre por errores comunes, como ingresar una letra donde va un "
        "número, escribir una ciudad que no existe o tener el CSV abierto en Excel."
    )

    pdf.subseccion("Ciberseguridad")
    pdf.parrafo(
        "El registro exige al menos 8 caracteres, mayúscula, minúscula, número y símbolo especial, "
        "sin espacios, sin incluir el nombre de usuario y evitando claves obvias como 12345678 o "
        "password. Si falta algún requisito, la app explica qué faltó y ofrece generar una clave "
        "aleatoria segura con la librería secrets. Además comparamos contraseñas con "
        "hmac.compare_digest y escapamos textos que empiecen con =, +, - o @ al escribir en CSV."
    )
    pdf.parrafo(
        "Como pide la consigna, usuarios_simulados.csv guarda las contraseñas en texto plano solo a "
        "modo de simulación. En la opción Acerca de... explicamos que en una aplicación real esto "
        "no debe hacerse y mostramos un ejemplo real de hashing con sal usando PBKDF2-HMAC-SHA256."
    )

    pdf.subseccion("Análisis de datos")
    pdf.parrafo(
        "Al analizar historial_global.csv normalizamos los nombres de las ciudades sacando tildes y "
        "mayúsculas para que Córdoba y cordoba cuenten como la misma ciudad. Calculamos total de "
        "consultas, temperatura promedio, ciudad más consultada (contemplando empates) y porcentajes "
        "de condiciones climáticas. Al pasar los datos a Excel, guardamos fechas y temperaturas como "
        "valores numéricos reales y no como texto."
    )

    pdf.subseccion("Inteligencia artificial")
    pdf.parrafo(
        "Para la opción 4 usamos la API de Google Gemini con el paquete actual google-genai y capa "
        "gratuita. Armamos un prompt con la ciudad, temperatura, sensación térmica, condición, "
        "humedad y viento para que sugiera ropa en pocas líneas. Si ocurre un error de cuota (429), "
        "red o modelo no disponible (404), la app lo captura, muestra un mensaje claro y sigue funcionando."
    )

    pdf.subseccion("Cloud computing y conectividad")
    pdf.parrafo(
        "La aplicación consume dos servicios externos por HTTPS (OpenWeatherMap vía requests con "
        "timeout de 10 segundos y Google Gemini). Las API keys no se escriben en el código: se "
        "guardan en un archivo local .env (ignorado por Git) y dejamos .env.example como plantilla."
    )

    # 4. Guía de usuario
    pdf.seccion("4. Guía rápida de usuario")
    pdf.vinetas(
        [
            "Instalar librerías: ejecutar pip install -r requirements.txt.",
            "Configurar claves: copiar .env.example como .env y pegar OPENWEATHER_API_KEY y GEMINI_API_KEY.",
            "Ejecutar la app: correr python main.py y registrarse o iniciar sesión.",
            "Generar gráficos: correr python scripts/generar_excel_graficos.py para actualizar entregables/GuardianClima_Graficos.xlsx.",
        ]
    )

    # 5. Desafíos y soluciones
    pdf.seccion("5. Desafíos y soluciones")
    pdf.vinetas(
        [
            "Viento en m/s: OpenWeatherMap con units=metric devuelve el viento en metros por segundo, así que multiplicamos el valor por 3.6 para guardarlo en km/h.",
            "Demora de activación de OpenWeatherMap: cuando creamos la key nueva devolvía 401 hasta que pasaron un par de horas; dejamos ese aviso en el mensaje de error 401.",
            "Cambio de modelos en Gemini: al probar gemini-2.5-flash nos devolvió error 404 porque dejó de estar habilitado para cuentas nuevas. Actualizamos el modelo por defecto a gemini-3.5-flash-lite y sumamos modelos de respaldo.",
            "Cuota gratuita (429) y archivos bloqueados: probamos qué pasa si Excel tiene abierto el CSV (PermissionError) o si Gemini se queda sin cuota (429), manejando ambos casos con mensajes claros sin que se caiga el programa.",
        ]
    )

    # 6. Conclusiones
    pdf.seccion("6. Conclusiones y aprendizajes")
    pdf.parrafo(
        "Este trabajo nos sirvió para conectar programación, seguridad, datos, IA y APIs en un "
        "proyecto real. Lo que más tiempo nos llevó fue probar y cubrir todos los errores posibles "
        "de red, archivos y contraseñas para que el usuario siempre tenga una respuesta clara y el "
        "programa no se rompa durante la ejecución."
    )

    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(ruta_salida))
    return True, f"PDF generado en: {ruta_salida}"


if __name__ == "__main__":
    ok, msg = generar_documento_pdf()
    print(msg)
    sys.exit(0 if ok else 1)
