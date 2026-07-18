# Pequeño Sistema Cognitivo (PSC) - MVCS

El **Pequeño Sistema Cognitivo (PSC)** es un asistente inteligente e híbrido (Humano-Máquina) desarrollado para el Ministerio de Vivienda, Construcción y Saneamiento (MVCS). Su objetivo principal es mitigar el riesgo de paralización en obras públicas de agua, saneamiento e infraestructura urbana mediante capacidades predictivas, deductivas y analógicas.

Inspirado en la arquitectura cognitiva **ACT-R (Adaptive Control of Thought-Rational)**, el sistema integra una memoria declarativa masiva con lógica procedimental y razonamiento basado en casos (CBR), transformando la gestión tradicional reactiva en una cultura preventiva basada en conocimiento.

---

## 🚀 Arquitectura Cognitiva del Sistema

El PSC opera estructurando el conocimiento del dominio sectorial en cuatro componentes principales:

1. **Módulo Perceptual:** Ingesta y limpieza automatizada de flujos de datos crudos provenientes de INFOBRAS, SIAF y la Matriz Única de Monitoreo del MVCS.
2. **Memoria Declarativa (Módulo Declarativo):** Base de conocimiento conformada por **3,714 registros históricos** de proyectos que actúan como hechos conocidos (Chunks).
3. **Memoria Procedimental (Módulo de Producción):** Reglas operativas lógicas (*IF-THEN*) basadas en la normativa técnica (ej. Ley N.° 31589) que evalúan desbalances físicos y financieros en tiempo real.
4. **Memoria Episódica (Motor CBR):** Biblioteca especializada compuesta por **33 casos reales de parálisis**, permitiendo al sistema recuperar y reutilizar lecciones del pasado mediante el algoritmo *K-Nearest Neighbors (KNN)*.

---

## 🛠️ Estructura del Proyecto

El backend está diseñado de manera modular para garantizar la escalabilidad y la separación de responsabilidades:

```text
backend/
│
├── data/
│   └── Matriz Única de Monitoreo - Consolidado_v2.xlsx  # Base de Conocimiento
│
├── core/
│   ├── __init__.py
│   ├── data_loader.py    # Ingesta y preprocesamiento de la memoria declarativa
│   ├── rule_engine.py    # Motor deductivo de producción (Reglas y Semáforos)
│   └── cbr_engine.py     # Motor analógico episódico (KNN)
│
├── api/
│   ├── __init__.py
│   ├── schemas.py        # Modelos Pydantic y documentación OpenAPI
│   └── router.py         # Controladores de rutas y endpoints REST
│
├── main.py               # Punto de entrada de la aplicación FastAPI
└── requirements.txt      # Dependencias del sistema