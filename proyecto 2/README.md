# 🌉 Calculadora — Puente Armadura Tipo Warren

Aplicación web profesional para análisis estructural de armaduras tipo Warren,  
desarrollada con **Streamlit** y **Plotly**. Lista para desplegarse en **Streamlit Cloud**.

---

## 📐 Características

| Módulo | Descripción |
|--------|-------------|
| **Motor de cálculo** | Método de secciones, reacciones, fuerzas internas en todos los miembros |
| **Evaluación de seguridad** | Esfuerzos admisibles con FS = 1.67 (AISC), clasificación SEGURO / LÍMITE / FALLA |
| **Materiales** | Acero A36, Acero A572, Aluminio 6061 |
| **Diagrama interactivo** | Armadura dibujada con Plotly: colores por tipo de esfuerzo, grosor por magnitud |
| **Historial** | Persistencia en JSON, visualización y borrado desde la interfaz |
| **Sugerencias** | Recomendaciones automáticas de diseño basadas en los resultados |

---

## 🗂 Estructura del proyecto

```
calculadora-warren/
│
├── app.py              ← Interfaz Streamlit (portada + calculadora)
├── warren.py           ← Motor de cálculo puro (sin UI)
├── requirements.txt    ← Dependencias para Streamlit Cloud
├── README.md           ← Este archivo
└── warren_history.json ← Generado automáticamente al calcular
```

---

## 🚀 Despliegue en Streamlit Cloud — Guía paso a paso

### Paso 1 — Crear el repositorio en GitHub

1. Entra a [github.com](https://github.com) e inicia sesión.
2. Haz clic en **"New repository"** (botón verde).
3. Ponle el nombre: `calculadora-warren`
4. Dejalo en **Public** (requerido para Streamlit Cloud gratuito).
5. **NO** marques ninguna opción de inicializar (sin README, sin .gitignore).
6. Haz clic en **"Create repository"**.

---

### Paso 2 — Subir los archivos al repositorio

#### Opción A — Desde la interfaz web de GitHub (más fácil)

1. En la página del repositorio recién creado, haz clic en **"uploading an existing file"**.
2. Arrastra y suelta los 4 archivos:
   - `app.py`
   - `warren.py`
   - `requirements.txt`
   - `README.md`
3. Escribe un mensaje de commit: `"Primera versión de la calculadora Warren"`
4. Haz clic en **"Commit changes"**.

#### Opción B — Desde la terminal con Git

```bash
# Clona el repositorio vacío
git clone https://github.com/TU_USUARIO/calculadora-warren.git
cd calculadora-warren

# Copia los archivos del proyecto a esta carpeta
# Luego:
git add .
git commit -m "Primera versión de la calculadora Warren"
git push origin main
```

---

### Paso 3 — Conectar con Streamlit Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io).
2. Inicia sesión con tu cuenta de **GitHub** (usa la misma cuenta del repositorio).
3. Haz clic en **"New app"**.

---

### Paso 4 — Configurar el despliegue

Completa el formulario con estos valores exactos:

| Campo | Valor |
|-------|-------|
| **Repository** | `TU_USUARIO/calculadora-warren` |
| **Branch** | `main` |
| **Main file path** | `app.py` |
| **App URL** (opcional) | `calculadora-warren` |

Haz clic en **"Deploy!"**

---

### Paso 5 — Verificar que funciona

- El despliegue tarda entre **1 y 3 minutos**.
- Una vez listo, Streamlit te dará una URL pública similar a:  
  `https://calculadora-warren.streamlit.app`
- Verifica que:
  - [x] La portada carga con el diseño oscuro y el botón de ingreso.
  - [x] El botón **"Ingresar a la Calculadora"** navega correctamente.
  - [x] El sidebar muestra los parámetros de entrada.
  - [x] El botón **CALCULAR** devuelve resultados en las 4 pestañas.
  - [x] El diagrama Plotly muestra la armadura con colores correctos.
  - [x] El historial guarda y muestra registros.

---

## 🔧 Resolución de errores comunes

### ❌ `ModuleNotFoundError: No module named 'plotly'`
**Causa:** `requirements.txt` mal escrito o no subido.  
**Solución:**
1. Verifica que `requirements.txt` exista en la raíz del repositorio.
2. Confirma que contiene exactamente:
   ```
   streamlit>=1.35.0
   plotly>=5.20.0
   pandas>=2.0.0
   ```
3. En Streamlit Cloud, ve a **"Manage app" → "Reboot app"**.

---

### ❌ `FileNotFoundError: warren.py not found`
**Causa:** `warren.py` no está en el repositorio o fue subido en una subcarpeta.  
**Solución:** Asegúrate de que `app.py` y `warren.py` estén en la **raíz** del repositorio, no dentro de ninguna carpeta.

---

### ❌ `StreamlitAPIException` en los `st.columns`
**Causa:** Versión muy antigua de Streamlit.  
**Solución:** El `requirements.txt` ya especifica `streamlit>=1.35.0`. Haz **"Reboot app"** para que instale la versión correcta.

---

### ❌ El historial no persiste entre sesiones en Streamlit Cloud
**Comportamiento esperado:** En Streamlit Cloud, el sistema de archivos es efímero. El historial (`warren_history.json`) se borra cuando la app se reinicia.  
**Nota:** Dentro de una misma sesión activa, el historial funciona correctamente. Para persistencia permanente se requeriría una base de datos externa (SQLite con volumen persistente, Supabase, etc.).

---

### ❌ La portada no muestra el estilo oscuro correctamente
**Causa:** El CSS de la hero section necesita que el `block-container` no tenga padding superior.  
**Solución:** Ya está manejado en el código. Si ves padding extra, en Streamlit Cloud ve a  
**Settings → Theme** y asegúrate de no tener un tema personalizado que sobreescriba el CSS.

---

## 📊 Parámetros de entrada

| Parámetro | Rango recomendado | Predeterminado |
|-----------|-------------------|----------------|
| Longitud L | 1 – 500 m | 20 m |
| Altura H | 0.5 – 100 m | 3 m |
| Número de paneles | 2 – 20 | 6 |
| Carga total P | 1 – 1,000,000 kN | 500 kN |
| Área de sección | 0.1 – 5,000 cm² | 50 cm² |
| Material | A36 / A572 / Al | Acero A36 |

---

## 🏗 Metodología de cálculo

- **Tipo de armadura:** Warren simétrica con paneles triangulares alternados.
- **Método:** Método de secciones (Ritter).
- **Carga:** Distribuida uniformemente en nodos del cordón superior.
- **Reacciones:** Ra = Rb = P_total / 2 (puente isostático).
- **Esfuerzo admisible:** σ_adm = Fy / FS, con FS = 1.67.
- **Clasificación de miembros:**
  - `SEGURO` → ratio ≤ 0.85
  - `LÍMITE` → 0.85 < ratio ≤ 1.00
  - `FALLA`  → ratio > 1.00

---

## 🏫 Información académica

**Proyecto Integrador — Ingeniería**  
Universidad Cardenal Miguel Obando y Bravo — **UNICA**

---

*Calculadora Warren v2.0 · Análisis estructural por método de secciones*
