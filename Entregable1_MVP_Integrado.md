# PORTADA

UNIVERSIDAD [NOMBRE DE LA INSTITUCION]

MAESTRIA EN ADMINISTRACION DE NEGOCIOS Y FINANZAS

PROYECTO FINAL:
SISTEMA DE ANALITICA INTEGRAL PARA OPTIMIZACION OPERATIVA Y FINANCIERA EN GYRKIN DYNAMICS

PRESENTA: Oscar Mario Gonzalez Pinto
MATERIA: Analitica de Datos Aplicada
DOCENTE: [Nombre del Docente]

QUERETARO, MEXICO
ABRIL 2026

---

## RESUMEN

Este documento integra el Entregable 1 con el estado real del MVP implementado para Gyrkin Dynamics. El problema de negocio abordado es la baja visibilidad de desempeno entre produccion CNC/3D, consumo de insumos, backlog y cumplimiento de ordenes. El modelo propuesto conecta la operacion diaria con una capa de analitica aplicada para toma de decisiones directivas.

La solucion se implemento con FastAPI, SQLAlchemy y SQLite como nucleo operativo, mas una capa de visualizacion ejecutiva con Alpine.js y Chart.js. Adicionalmente, se define una extension analitica con PySpark y Pandas/Plotly para escalar el procesamiento y la exploracion de datos historicos y de telemetria. Esta arquitectura permite pasar de reporteo reactivo a gestion por indicadores, con trazabilidad desde KPI agregado hasta detalle de orden y pieza.

Como resultado, el MVP ya permite responder preguntas criticas de direccion sobre merma, riesgo operativo, productividad, backlog y cumplimiento. En terminos de evolucion, se establece una hoja de ruta para robustecer plataforma y analitica predictiva, manteniendo rigor financiero y control operativo.

---

## INDICE

1. Introduccion
2. Desarrollo del Proyecto
   1. Seleccion de la empresa
   2. Definicion de objetivos y alcance
   3. Identificacion de datos relevantes
   4. Mapeo de procesos de negocio
   5. Recopilacion e integracion de datos
   6. Analisis e interpretacion de la base de datos
3. Conclusiones
4. Referencias
5. Anexos

---

## 1. INTRODUCCION

En manufactura digital, la rentabilidad depende de controlar variaciones pequenas pero acumulativas: desperdicio de material, tiempos improductivos, retrabajo por validacion y desalineacion entre capacidad y demanda. En Gyrkin Dynamics, estos factores conviven con la necesidad de decidir con rapidez en un entorno de alta personalizacion.

El Entregable 1 planteaba el marco de analitica para convertir datos operativos en decisiones. El MVP implementado confirma la viabilidad de ese enfoque: hoy existe un sistema funcional que integra datos de ordenes, piezas, mockups, asignaciones y produccion en vistas ejecutivas y operativas.

El valor de este proyecto no radica solo en almacenar informacion, sino en habilitar una lectura directiva accionable: donde esta el costo oculto, que ordenes concentran riesgo, que tecnologia esta tensionada y donde conviene intervenir primero para proteger margen.

---

## 2. DESARROLLO DEL PROYECTO

### 1. Seleccion de la empresa

1.1 Nombre: Gyrkin Dynamics.

1.2 Giro: manufactura digital avanzada (CNC e impresion 3D) y desarrollo de soluciones tecnologicas.

1.3 Contexto estrategico: operacion hibrida con alta exigencia en costo unitario, tiempos de entrega y calidad de validacion tecnica.

### 2. Definicion de objetivos y alcance

2.1 Objetivo general:
Implementar un sistema de analitica descriptiva y diagnostica para reducir merma, mejorar cumplimiento y priorizar decisiones operativas con impacto financiero.

2.2 Objetivos especificos:

1. Medir backlog, cumplimiento y productividad por periodo.
2. Identificar concentracion de desperdicio por material y proceso.
3. Priorizar ordenes con mayor riesgo operativo.
4. Dar trazabilidad de punta a punta desde KPI a orden individual.

2.3 Preguntas clave de negocio:

1. Donde se concentra la merma de mayor impacto economico.
2. Que proporcion del backlog compromete servicio y rentabilidad.
3. Como se distribuye el riesgo entre CNC y 3D.
4. Que acciones de capacidad y secuenciacion tienen mayor retorno.

### 3. Identificacion de datos relevantes

3.1 Datos operativos:

- Orden, cliente, estado, fechas.
- Maquina, tecnologia y ruta de proceso.
- Material, cantidad y desperdicio.
- Piezas por orden y resultados de mockups.
- Asignaciones de produccion por pieza.

3.2 Datos analiticos para direccion:

- Cumplimiento de ordenes.
- Backlog total y por tecnologia.
- Tasa de desperdicio y merma por orden.
- Aprobacion de mockups y riesgo de retrabajo.
- Productividad diaria y carga de capacidad.

3.3 Justificacion:
Esta combinacion permite unir eficiencia operativa con lectura financiera, que es el objetivo de una maestria orientada a administracion y finanzas.

### 4. Mapeo de procesos de negocio

4.1 Flujo principal cubierto por el MVP:

1. Alta y seguimiento de orden.
2. Desglose por piezas.
3. Validacion por mockups.
4. Asignacion de maquina y material.
5. Ejecucion de produccion.
6. Medicion de desperdicio y estado.
7. Consolidacion en tablero directivo.

4.2 Valor gerencial del flujo:
Permite pasar de seguimiento aislado por area a un control integral con capacidad de escalar decisiones.

### 5. Recopilacion, integracion y organizacion de datos

5.1 Implementacion operativa del MVP (ya ejecutada)

- Backend: FastAPI.
- Persistencia relacional: SQLAlchemy + SQLite.
- Modelo de datos: Machine, Material, Order, ProductionRecord, Piece, OrderPiece, MockupTest, ProductionAllocation.
- Visualizacion: Dashboard, Maquinas, Produccion, Detalle de Orden.

5.2 Ejemplo de modelado con SQLAlchemy

```python
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    order_number = Column(String, unique=True)
    customer = Column(String)
    status = Column(String)
    quantity = Column(Float)
    created_at = Column(DateTime)

engine = create_engine("sqlite:///gyrkin_dynamics.db")
Base.metadata.create_all(engine)
```

5.3 Capa de procesamiento masivo con PySpark (integracion academica)

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("GyrkinMVPAnalytics").getOrCreate()

df = spark.read.csv("telemetria_planta.csv", header=True, inferSchema=True)

df_limpio = df.filter(df["vibracion"] < 0.08)
```

5.4 Capa de analisis exploratorio con Pandas y visualizacion Plotly

```python
import pandas as pd
import plotly.express as px

df_kpi = pd.DataFrame({
    "tecnologia": ["CNC", "3D"],
    "backlog": [79, 57],
    "waste_rate": [4.6, 3.2]
})

fig = px.bar(df_kpi, x="tecnologia", y="backlog", color="waste_rate",
             title="Backlog por tecnologia y tasa de desperdicio")
fig.show()
```

### 6. Analisis e interpretacion de la base de datos

6.1 Hallazgos operativos del MVP:

1. Se puede aislar backlog por tecnologia y detectar carga asimetrica.
2. Es posible ubicar materiales con mayor merma y costo acumulado.
3. El riesgo operativo puede priorizarse con combinacion de estado, merma y validacion de mockups.
4. La trazabilidad por orden facilita accion correctiva puntual.

6.2 Implicacion directiva:

- Mejor priorizacion de recursos.
- Menor dependencia de decisiones intuitivas.
- Mayor control sobre margen operativo.

6.3 Decisiones recomendadas desde datos:

1. Reasignar capacidad segun backlog y criticidad.
2. Estandarizar configuraciones en materiales de mayor merma.
3. Endurecer puerta de calidad en mockups para reducir retrabajo.
4. Definir umbrales de escalamiento para ordenes criticas.

---

## 3. CONCLUSIONES

La integracion entre Entregable 1 y el MVP implementado demuestra que el modelo propuesto es viable tecnica y gerencialmente. El proyecto logro pasar de una propuesta conceptual a una plataforma funcional con utilidad directiva concreta.

Desde la perspectiva de administracion y finanzas, el aporte principal es la capacidad de conectar la operacion con decisiones de impacto economico. No se trata solo de visualizar indicadores, sino de reducir incertidumbre en la asignacion de capacidad, controlar merma y mejorar cumplimiento con evidencia cuantitativa.

El MVP ya cumple con una funcion de inteligencia operativa para direccion. Al mismo tiempo, deja clara su frontera de madurez: requiere evolucion de infraestructura para escala productiva, mayor observabilidad y pruebas de carga para un entorno publico.

En sintesis, el proyecto valida una tesis clave de maestria: la ventaja competitiva sostenible surge cuando el dato se convierte en sistema de decision y no en reporte aislado.

---

## 4. REFERENCIAS

1. Davenport, T. H. (2018). The AI Advantage. MIT Press.
2. Provost, F., & Fawcett, T. (2013). Data Science for Business. O Reilly.
3. SQLAlchemy Documentation (2025).
4. FastAPI Documentation (2025).
5. Apache Spark Documentation (2026).
6. Plotly Documentation (2026).
7. McKinney, W. (2022). Python for Data Analysis. O Reilly.
8. Notas de clase de Analitica de Datos Aplicada (2026).

---

## 5. ANEXOS

### Anexo A. Mapa de KPIs directivos del MVP

- Cumplimiento de ordenes
- Backlog total y por tecnologia
- Tasa de desperdicio
- Merma por orden
- Aprobacion de mockups
- Productividad diaria

### Anexo B. Entidades de datos implementadas

- Machine
- Material
- Order
- ProductionRecord
- Piece
- OrderPiece
- MockupTest
- ProductionAllocation

### Anexo C. Scripts de calidad visual y accesibilidad

- Auditoria de contraste
- Auditoria de teclado
- Regresion visual

### Anexo D. Ruta de evolucion a produccion

1. Migracion de SQLite a PostgreSQL.
2. Endurecimiento de seguridad y despliegue.
3. Monitoreo, alertas y pruebas de carga.
4. Evolucion a analitica predictiva.
