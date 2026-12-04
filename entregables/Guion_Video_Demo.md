# Guion para el Video Demo - GuardianClima ITBA

> Guía interna para grabar el video del grupo. **No incluir este archivo ni `.env` dentro del `.zip` de entrega.**

**Duración obligatoria:** entre **5 y 7 minutos** (apuntar a ~6 minutos).  
**Límite del campus:** **50 MB máximo** (subir directo al campus, sin links de Drive).

---

## Antes de empezar a grabar
- Verificá que `.env` tiene tus API keys andando y **no abras `.env` en pantalla** (mostrá solo `.env.example` y `.gitignore`).
- Subí un poco el tamaño de letra de la terminal para que se lea bien en 720p.

---

## Orden sugerido (aprox. 6 minutos)

1. **00:00 – 00:45 | Presentación y estructura**
   - Presentar al **Equipo GuardianClima**: Cossutta Meyer Ezequiel, Faubel Gruber Dylan, Feversani Juan Ignacio y Ramos Joaquin.
   - Mostrar rápido las carpetas (`main.py`, `src/`, `.env.example`, `.gitignore`) y explicar que las claves van en `.env`.

2. **00:45 – 02:15 | Menú de Acceso y registro**
   - Correr `python main.py`.
   - Entrar a **Opción 2 (Registrar nuevo usuario)**.
   - Probar primero una clave débil (ej. `1234`) para mostrar las reglas que fallan y las recomendaciones.
   - Probar generar una sugerencia o ingresar una clave fuerte (ej. `ClimaItba!2026`) para mostrar el auto-login.

3. **02:15 – 03:30 | Clima actual e historial personal**
   - En el Menú Principal, entrar a **Opción 1** y consultar 2 ciudades (ej. `Buenos Aires` y `Mendoza`).
   - Entrar a **Opción 2** y buscar `Buenos Aires` para mostrar el historial filtrado por usuario y ordenado por fecha.

4. **03:30 – 04:30 | Estadísticas y Consejo IA**
   - Entrar a **Opción 3** para ver ciudad más consultada, total de consultas y promedio global.
   - Entrar a **Opción 4** usando la última consulta para mostrar el consejo de vestimenta generado con Google Gemini (`gemini-3.5-flash-lite`).

5. **04:30 – 05:25 | Acerca de..., CSVs y gráficos en Excel**
   - Entrar a **Opción 5 (Acerca de...)** mostrando la explicación de hashing real vs. texto plano.
   - Cerrar sesión (**Opción 6**), salir (**Opción 3**) y abrir `usuarios_simulados.csv`, `historial_global.csv` y `entregables/GuardianClima_Graficos.xlsx` con los 3 gráficos.

6. **05:25 – 06:00 | Login con usuario creado y cierre**
   - Volver a correr `python main.py` y mostrar rápido un **Iniciar sesión** exitoso con el usuario recién creado.

---

## Comprimir el video si pesa más de 50 MB

```powershell
ffmpeg -i video_original.mp4 -vf "scale=-2:720" -c:v libx264 -crf 26 -preset slow -c:a aac -b:a 96k -movflags +faststart video_guardianclima_entrega.mp4
```
