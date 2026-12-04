# GuardianClima ITBA

Aplicación de consola en Python para el Challenge Tecnológico Integrador **GuardianClima ITBA**. Permite registrar usuarios validando contraseñas seguras, consultar el clima actual, guardar un historial compartido en CSV, ver estadísticas globales y pedir consejos de vestimenta usando IA.

**Grupo:** Equipo GuardianClima  
**Integrantes:**
- Cossutta Meyer Ezequiel
- Faubel Gruber Dylan
- Feversani Juan Ignacio
- Ramos Joaquin

---

## Instalación y librerías

Requiere Python 3.10 o superior. Para instalar las dependencias desde la carpeta del proyecto:

```powershell
pip install -r requirements.txt
```

Se utilizan `requests`, `python-dotenv`, `google-genai`, `colorama`, `openpyxl` y `fpdf2`.

---

## Configuración de las API keys

Las claves se cargan desde un archivo `.env` local que no se incluye en la entrega ni se sube al repositorio.

1. Copiá `.env.example` con el nombre `.env`.
2. Conseguí tus claves gratuitas:
   - **OpenWeatherMap (`OPENWEATHER_API_KEY`):** en [https://openweathermap.org/](https://openweathermap.org/) (sección *API keys*). Una clave recién creada puede tardar hasta 2 horas en activarse.
   - **Google Gemini (`GEMINI_API_KEY`):** en Google AI Studio ([https://aistudio.google.com/](https://aistudio.google.com/)).
   - **Modelo (`GEMINI_MODEL`):** por defecto usamos `gemini-3.5-flash-lite` (podés ver los modelos gratuitos vigentes en [https://ai.google.dev/gemini-api/docs/models](https://ai.google.dev/gemini-api/docs/models)).

---

## Ejecución y flujo de menús

Para iniciar la aplicación:

```powershell
python main.py
```

### Menú de Acceso
1. **Iniciar sesión:** pide usuario y contraseña y los verifica contra `usuarios_simulados.csv` (hasta 3 intentos antes de volver al menú).
2. **Registrar nuevo usuario:** valida el nombre de usuario y exige una contraseña segura (mínimo 8 caracteres, mayúscula, minúscula, número, símbolo, sin espacios ni usuario). Si falla, detalla qué faltó y permite generar una sugerencia aleatoria con `secrets`. Al completar el registro entra directo al menú principal.
3. **Salir:** cierra la aplicación.

### Menú Principal
1. **Consultar clima actual y guardar en historial global:** busca la ciudad en OpenWeatherMap, muestra los datos (con el viento convertido a km/h) y guarda la consulta en `historial_global.csv`.
2. **Ver mi historial personal de consultas por ciudad:** filtra `historial_global.csv` por el usuario activo y la ciudad elegida, mostrando los registros ordenados por fecha.
3. **Estadísticas globales de uso y exportar historial completo:** calcula la ciudad más consultada, el total de consultas, la temperatura promedio y el detalle por ciudad y condición climática sobre todo `historial_global.csv`.
4. **Consejo IA - ¿Cómo me visto hoy?:** envía los datos climáticos a Google Gemini (`google-genai`) para recomendar vestimenta. Si la API falla por cuota (`429`), modelo (`404`) o conexión, muestra un aviso y el programa sigue funcionando.
5. **Acerca de...:** resume cómo se usa cada menú, cómo funciona por dentro, la aclaración de que `usuarios_simulados.csv` guarda texto plano solo como simulación (con un ejemplo real de hashing `PBKDF2-HMAC-SHA256`) y los integrantes del equipo.
6. **Cerrar sesión:** vuelve al Menú de Acceso.

---

## Funciones extra

- Generador automático de contraseñas seguras con `secrets` si falla la validación en el registro.
- Ejemplo en vivo de hashing con sal (`PBKDF2-HMAC-SHA256`) dentro de *Acerca de...*.
- Manejo de archivo bloqueado si Excel tiene abierto alguno de los CSV (`PermissionError`), respaldo automático de modelos Gemini ante error `404` y ocultamiento de API keys en mensajes de error.
- Scripts en `scripts/` para generar el Excel de gráficos y el PDF del proyecto.

---

## Gráficos en Excel y pruebas

Para generar o actualizar `entregables/GuardianClima_Graficos.xlsx` con los 3 gráficos (barras por ciudad, líneas de temperatura y torta de condiciones climáticas) a partir de `historial_global.csv`:

```powershell
python scripts/generar_excel_graficos.py
```

Para correr las pruebas unitarias:

```powershell
python -m unittest discover -s tests -v
```
