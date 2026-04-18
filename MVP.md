# MVP Analitica de Datos - Gyrkin Dynamics

## 1. Resumen Ejecutivo

Este documento consolida la propuesta y el estado real del MVP de analitica de datos para Gyrkin Dynamics, enfocado en manufactura CNC y 3D.

El problema de negocio atendido es la falta de visibilidad operativa sobre:

- desperdicio de material por orden, pieza y proceso
- backlog y cumplimiento de ordenes
- rendimiento por maquina y tecnologia
- riesgo operativo en periodos criticos

El MVP implementado integra captura y explotacion de datos con FastAPI, SQLAlchemy y SQLite, y entrega visualizacion ejecutiva y operativa en 4 vistas:

- Dashboard general
- Maquinas
- Produccion
- Detalle de orden

El sistema ya permite pasar de monitoreo reactivo a decisiones guiadas por datos, con trazabilidad desde KPI ejecutivo hasta orden individual.

---

## 2. Empresa y Contexto

- Empresa: Gyrkin Dynamics
- Giro: manufactura digital avanzada y desarrollo de soluciones tecnicas
- Ambito MVP: operacion de manufactura (CNC y 3D)
- Rol de negocio principal: direccion y gestion operativa basada en evidencia

---

## 3. Objetivo del MVP

### Objetivo general

Reducir variabilidad operativa y desperdicio de insumos mediante analitica descriptiva y diagnostica en el flujo de ordenes de manufactura.

### Objetivos especificos

1. Medir cumplimiento, backlog y eficiencia por periodo.
2. Identificar materiales y procesos con mayor merma.
3. Priorizar acciones por riesgo operativo.
4. Habilitar trazabilidad de orden de punta a punta.

---

## 4. Preguntas de Negocio que Responde el MVP

1. Cual es el nivel de cumplimiento en el periodo seleccionado.
2. Cuanto backlog existe y como se distribuye entre CNC y 3D.
3. Que materiales generan mas desperdicio y costo.
4. Que ordenes estan en mayor riesgo operativo.
5. Que impacto tiene la aprobacion de mockups en retrabajo y flujo.
6. Que maquinas o rutas concentran desviaciones.

---

## 5. Alcance Funcional Implementado

### 5.1 Dashboard

- KPI globales de operacion
- comparativas OEE
- distribucion de desperdicio
- estado de ordenes
- tabla de ordenes con navegacion a detalle

### 5.2 Maquinas

- vista por tipo y por maquina
- desperdicio y costo acumulado
- detalle por material
- ordenes recientes por maquina

### 5.3 Produccion

- filtros de periodo (mes, semana, rango)
- resumen ejecutivo C-Level
- riesgo operativo
- top ordenes criticas
- tabs operativos: resumen, ordenes, asignaciones, mockups

### 5.4 Detalle de Orden

- estado de la orden
- piezas asociadas
- resultados de mockups
- asignaciones de produccion y material

---

## 6. Arquitectura Tecnica del MVP

- Backend: FastAPI
- ORM: SQLAlchemy
- DB: SQLite
- Frontend de vistas: HTML + Alpine.js + Chart.js + DaisyUI/Tailwind
- Orquestacion: Docker Compose

### Componentes clave

1. API backend para metricas, maquinas, produccion y ordenes.
2. Render server-side de plantillas HTML.
3. Capa de datos relacional para ordenes, piezas, mockups y asignaciones.
4. Panel visual para uso directivo y operativo.

---

## 7. Modelo de Datos del MVP

Entidades principales implementadas:

- Machine
- Material
- Order
- ProductionRecord
- Piece
- OrderPiece
- MockupTest
- ProductionAllocation

Relaciones de valor:

- una orden conecta cliente, maquina y material
- una orden contiene multiples piezas
- cada pieza puede tener multiples mockups
- cada pieza puede tener asignacion de maquina y consumo/desperdicio

Esto permite medir variacion operativa en varios niveles: orden, pieza, material, tecnologia y periodo.

---

## 8. Datos Relevantes y KPIs

### Datos usados en decision

- orden, estado, cliente, maquina, tecnologia
- material y cantidad
- desperdicio en kg y costo
- aprobacion/rechazo de mockups
- fechas de creacion, proceso y cierre

### KPIs ejecutivos mostrados

- ordenes totales y tasa de cumplimiento
- backlog total y participacion CNC/3D
- material asignado y desperdicio total
- tasa de desperdicio y merma por orden
- tasa de aprobacion de mockups
- productividad diaria

---

## 9. Proceso de Negocio Cubierto

Flujo de valor modelado en el MVP:

1. Ingreso y seguimiento de orden
2. Desglose por piezas
3. Validacion por mockups
4. Asignacion a maquina y material
5. Ejecucion de produccion
6. Medicion de desperdicio y estado
7. Consolidacion en tablero directivo

---

## 10. Analisis e Interpretacion Operativa

Con el MVP se pueden detectar patrones como:

- materiales con mayor desviacion de consumo
- acumulacion de backlog por tecnologia
- riesgo por combinacion de backlog alto + baja aprobacion de mockup + merma elevada
- ordenes que requieren escalamiento inmediato

Nota: cualquier porcentaje de mejora debe reportarse como resultado medido en operacion real, no como supuesto.

---

## 11. Calidad, Usabilidad y Confiabilidad del MVP

Mejoras aplicadas en la implementacion:

1. Navegacion completa entre vistas y detalle de orden.
2. Cohesion visual y contraste de texto validado.
3. Auditoria de accesibilidad y calidad UI automatizada.
4. Build local de estilos (sin dependencia de CDN en runtime de plantillas backend).
5. Documentacion operativa de entorno y variables.

Auditorias disponibles:

- contraste
- navegacion por teclado
- regresion visual

---

## 12. Limitaciones Actuales

1. Base de datos SQLite, adecuada para MVP pero no para alta concurrencia.
2. Sin capa completa de observabilidad productiva (alertas y monitoreo avanzado).
3. Sin pruebas de carga de alto volumen en entorno publico.
4. Seguridad de borde y politicas avanzadas aun por endurecer para produccion abierta.

---

## 13. Hoja de Ruta Recomendada

### Fase 1 - Consolidacion operativa

1. Mantener auditorias UI en cada cambio.
2. Estabilizar baseline visual por release.
3. Definir metas KPI por tecnologia y material.

### Fase 2 - Endurecimiento productivo

1. Migrar a PostgreSQL.
2. Implementar despliegue con reverse proxy y HTTPS.
3. Agregar logs estructurados, metricas y alertas.

### Fase 3 - Analitica avanzada

1. Alertas predictivas de riesgo por orden.
2. Segmentacion por cliente, material y complejidad.
3. Proyeccion de capacidad y desperdicio por ventana temporal.

---

## 14. Conclusiones

El MVP cumple su objetivo principal: transformar datos operativos dispersos en una vista accionable para direccion y operaciones.

A nivel directivo, ya permite responder preguntas criticas de cumplimiento, backlog, desperdicio, riesgo y priorizacion.

A nivel tecnico, la arquitectura implementada es adecuada para validacion de negocio, con una ruta clara para evolucionar a produccion empresarial.

El siguiente salto de valor no depende de redisenar el MVP, sino de:

1. operar con disciplina de medicion
2. cerrar brechas de entorno productivo
3. iterar KPIs y modelos de decision con datos reales de uso
