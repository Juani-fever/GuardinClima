# GuardianClima ITBA

Aplicación de consola en Python para el Challenge Tecnológico Integrador **GuardianClima ITBA**. Permite registrar usuarios validando contraseñas seguras, consultar el clima actual de cualquier ciudad, guardar un historial compartido en CSV, ver estadísticas globales de uso y pedir consejos de vestimenta con IA.

**Grupo:** Equipo GuardianClima  
**Integrantes:**
- Cossutta Meyer Ezequiel
- Faubel Gruber Dylan
- Feversani Juan Ignacio
- Ramos Joaquin

---

## Instalación y librerías

El proyecto funciona con Python 3.10 o superior. Para preparar el entorno e instalar las dependencias desde la raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Librerías incluidas en `requirements.txt`:
- `requests`: consultas HTTP a OpenWeatherMap.
- `python-dotenv`: lectura de las API keys desde el archivo `.env`.
- `google-genai`: SDK oficial de Google Gemini para generar los consejos de vestimenta.
- `colorama`: mensajes coloreados en consola.

---

## Configuración de las API keys

Las claves reales no se escriben en el código ni se suben al repositorio (`.env` está excluido en `.gitignore`). Cada persona que ejecuta el proyecto usa sus propias credenciales gratuitas:

1. Copiá `.env.example` con el nombre `.env` en la carpeta principal.
2. Completá tus dos claves en el archivo `.env`:
   - **OpenWeatherMap (`OPENWEATHER_API_KEY`):** creá una cuenta en [https://openweathermap.org/](https://openweathermap.org/) y copiá tu key desde la sección *API keys*. Tené en cuenta que una key recién creada puede tardar hasta ~2 horas en activarse.
   - **Google Gemini (`GEMINI_API_KEY`):** generá una key gratuita en Google AI Studio ([https://aistudio.google.com/](https://aistudio.google.com/)).
   - **Modelo (`GEMINI_MODEL`):** por defecto usamos `gemini-3.5-flash-lite` (podés verificar los modelos gratuitos vigentes en [https://ai.google.dev/gemini-api/docs/models](https://ai.google.dev/gemini-api/docs/models)).

---

## Cómo ejecutar la app y flujo de menús

Para iniciar el programa desde la consola:

```powershell
python main.py
```

### Menú de Acceso (Pre-Login)
1. **Iniciar sesión:** pide nombre de usuario y contraseña, y los valida contra `usuarios_simulados.csv` (permite hasta 3 intentos fallidos antes de volver al menú).
2. **Registrar nuevo usuario:** comprueba que el nombre de usuario esté disponible y valida que la contraseña cumpla los criterios de seguridad (mínimo 8 caracteres, mayúscula, minúscula, número, símbolo especial, sin espacios ni comas, distinta del usuario y no predecible). Si falla, explica qué reglas incumplió y sugiere cómo mejorarla. Al terminar el registro entra directo al Menú Principal.
3. **Salir de la aplicación:** cierra el programa.

### Menú Principal (Post-Login)
1. **Consultar clima actual y guardar en historial global:** pide una ciudad, consulta OpenWeatherMap (temperatura, sensación térmica, humedad, descripción y viento convertido a km/h), muestra los datos en pantalla y agrega la fila en `historial_global.csv`.
2. **Ver mi historial personal de consultas por ciudad:** muestra las ciudades que consultó el usuario logueado, filtra `historial_global.csv` por ese usuario y la ciudad elegida, y ordena los resultados por fecha y hora.
3. **Estadísticas globales de uso y exportar historial completo:** procesa todo `historial_global.csv` para mostrar la ciudad más consultada, la cantidad total de consultas, la temperatura promedio registrada y el resumen por ciudad y condición climática.
4. **Consejo IA - ¿Cómo me visto hoy?:** toma la última consulta (o permite elegir una del historial o hacer una nueva) y la envía a Google Gemini para recomendar vestimenta. Si la API devuelve un error (cuota agotada `429`, modelo no disponible `404` o falta de conexión), muestra el aviso y el programa sigue funcionando sin romperse.
5. **Acerca de...:** explica cómo se usa cada menú, cómo funciona el sistema por dentro, por qué guardar contraseñas en texto plano en `usuarios_simulados.csv` es solo una simulación educativa (mencionando la técnica real de hashing) y muestra los nombres del grupo.
6. **Cerrar sesión:** cierra la sesión actual y vuelve al Menú de Acceso.

---

## Persistencia CSV y gráficos

La aplicación genera y actualiza automáticamente por código `usuarios_simulados.csv` e `historial_global.csv`. Los gráficos pedidos para la entrega (barras de consultas por ciudad, líneas de evolución de temperatura y torta de condiciones climáticas) se arman aparte en Excel o Google Sheets importando `historial_global.csv`.

---

## Funciones extra

- Generador automático de contraseñas seguras usando `secrets` si el usuario falla la validación durante el registro.
- Límite de 3 intentos consecutivos en el inicio de sesión y comparación de credenciales con `hmac.compare_digest`.
- Demostración real en vivo de hashing con sal (`PBKDF2-HMAC-SHA256`) dentro de la opción *Acerca de...*.
- Búsqueda tolerante a mayúsculas y tildes en el historial personal y en las estadísticas globales.
- Manejo de errores específicos: archivo CSV abierto en Excel (`PermissionError`), respaldo automático de modelos Flash ante error `404` en Gemini y ocultamiento de API keys si aparecen en mensajes HTTP.

---

## Pruebas unitarias

Para correr los tests automatizados (simulan las APIs externas sin consumir cuota):

```powershell
python -m unittest discover -s tests -v
```
