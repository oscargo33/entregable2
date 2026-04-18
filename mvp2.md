# MVP2 - Modelo de Analitica para Decision Directiva en Gyrkin Dynamics

## Resumen Ejecutivo

Este documento presenta una version ejecutiva de nivel maestria del MVP de analitica de datos implementado para Gyrkin Dynamics. El enfoque no se limita a describir una solucion tecnica; articula un sistema de gestion basado en datos para reducir desperdicio, controlar riesgo operativo y mejorar la asignacion de capacidad en manufactura CNC y 3D.

El MVP ya operativo demuestra tres capacidades nucleares:

1. Observabilidad transversal del proceso productivo, desde KPI agregado hasta orden individual.
2. Diagnostico de desviaciones (merma, backlog, cumplimiento) por periodo, tecnologia y material.
3. Priorizacion de decisiones mediante indicadores de riesgo operativo accionable.

La tesis de valor del modelo es clara: transformar una operacion orientada al seguimiento reactivo en una operacion dirigida por evidencia cuantitativa y trazable.

---

## 1. Planteamiento Estrategico del Problema

En manufactura digital, la rentabilidad se erosiona por desviaciones pequenas pero recurrentes: desperdicio de insumo, retrabajo por validaciones incompletas, cuellos de botella de capacidad y variabilidad de tiempos de ciclo.

En el contexto de Gyrkin Dynamics, el problema central es la ausencia de una capa de inteligencia operativa integrada que responda, en tiempo util, preguntas de direccion como:

- donde se concentra la perdida economica por merma
- que parte del backlog compromete cumplimiento
- que combinacion de factores eleva riesgo operacional
- que decisiones de reasignacion de capacidad maximizan impacto

Este MVP atiende exactamente esa brecha.

---

## 2. Objetivo General y Objetivos de Gestion

## Objetivo general

Institucionalizar un sistema de analitica descriptiva y diagnostica para soportar decisiones directivas sobre eficiencia, costo y riesgo en la operacion de manufactura.

## Objetivos de gestion

1. Controlar desperdicio por orden, pieza y material.
2. Medir cumplimiento y backlog con granularidad temporal.
3. Identificar riesgos operativos y ordenes criticas.
4. Mejorar trazabilidad ejecutiva de punta a punta.
5. Crear una base metodologica para evolucionar a analitica predictiva.

---

## 3. Alcance Real del MVP Implementado

El alcance no es teorico; corresponde a componentes ya funcionales.

## 3.1 Vista Dashboard

- KPIs globales de operacion
- comparativas de OEE
- distribucion de desperdicio
- estado de ordenes
- enlace directo a detalle por orden

## 3.2 Vista Maquinas

- desempeno por tipo y por maquina
- desperdicio y costo acumulado
- detalle de merma por material
- ordenes recientes por equipo

## 3.3 Vista Produccion

- filtros por mes, semana y rango personalizado
- resumen ejecutivo C-Level
- modulo de riesgo operativo
- top de ordenes criticas
- tabs operativos para seguimiento tactico

## 3.4 Vista Detalle de Orden

- estado integral de la orden
- piezas y avances
- trazabilidad de mockups
- asignaciones de produccion y consumo de material

---

## 4. Marco de Datos y Arquitectura de Referencia

## Stack implementado

- FastAPI (servicios y endpoints)
- SQLAlchemy (modelo relacional)
- SQLite (persistencia MVP)
- HTML + Alpine.js + Chart.js + DaisyUI/Tailwind (capa visual)
- Docker Compose (orquestacion de entorno)

## Entidades de negocio modeladas

- Machine
- Material
- Order
- ProductionRecord
- Piece
- OrderPiece
- MockupTest
- ProductionAllocation

Este modelo habilita analisis multi-nivel: orden, pieza, material, maquina, tecnologia y periodo.

---

## 5. Sistema de Indicadores para Direccion

El MVP entrega un sistema minimo viable de KPIs con utilidad directiva inmediata:

1. Cumplimiento y tasa de cierre de ordenes.
2. Backlog total y composicion CNC vs 3D.
3. Material asignado, desperdicio total y tasa de merma.
4. Merma economica por orden (proxy de costo oculto).
5. Nivel de aprobacion de mockups y riesgo de retrabajo.
6. Productividad diaria y carga por tecnologia.

El diseno del tablero permite navegar de macro a micro sin ruptura de contexto.

---

## 6. Capacidad de Respuesta Ejecutiva

Con el estado actual, el sistema puede responder en forma operativa preguntas de direccion como:

- cual es la exposicion actual de backlog critico
- que materiales penalizan mas la rentabilidad
- donde estan los principales cuellos de capacidad
- que ordenes deben escalarse de inmediato
- cual es la relacion entre aprobacion de mockup y retraso operativo

No se trata de reporteo descriptivo aislado; es soporte concreto de priorizacion.

---

## 7. Calidad del MVP y Confiabilidad de Uso

Durante la implementacion se incorporaron controles de calidad que elevan confiabilidad del resultado:

1. Navegacion integral entre vistas y detalle de orden.
2. Homologacion visual y de contraste en toda la UI.
3. Auditorias automatizadas de contraste, teclado y regresion visual.
4. Build local de estilos para evitar dependencia de CDN en runtime.
5. Documentacion tecnica y operativa del entorno.

Este punto es relevante a nivel maestria: la calidad de decision depende de la calidad del instrumento que presenta la informacion.

---

## 8. Interpretacion Gerencial de Hallazgos

El valor analitico del MVP radica en detectar patrones de accion, no solo metricas:

1. Concentracion de merma en materiales especificos.
2. Acumulacion asimetrica de backlog por tecnologia.
3. Riesgo compuesto por backlog alto + baja aprobacion + merma elevada.
4. Ordenes con impacto desproporcionado sobre cumplimiento.

Implicacion directiva: cada hallazgo debe mapearse a una accion correctiva concreta (reasignacion, estandarizacion, ajuste de politica de validacion o rediseno de secuencia operativa).

---

## 9. Limitaciones Metodologicas y Tecnicas

Para mantener rigor analitico, se explicitan limites actuales:

1. Persistencia en SQLite: adecuada para validacion, no para escala transaccional alta.
2. Observabilidad avanzada aun parcial (sin stack completo de monitoreo y alertas).
3. Sin pruebas de carga de escenario publico sostenido.
4. Endurecimiento de seguridad de borde pendiente para exposicion abierta.

Estas limitaciones no invalidan el MVP; delimitan su madurez operacional.

---

## 10. Roadmap de Evolucion (Enfoque de Maestria)

## Fase A - Consolidacion de gobierno operativo

1. Formalizar metas KPI por tecnologia, material y cliente.
2. Establecer cadencia de revision directiva (semanal y mensual).
3. Definir umbrales de riesgo y reglas de escalamiento.

## Fase B - Madurez de plataforma

1. Migrar a PostgreSQL para concurrencia y consistencia a escala.
2. Implementar despliegue endurecido con HTTPS y reverse proxy.
3. Integrar observabilidad (logs estructurados, metricas, alertas).

## Fase C - Analitica avanzada y ventaja competitiva

1. Modelos de alerta temprana de incumplimiento.
2. Proyecciones de capacidad y merma por ventana temporal.
3. Segmentacion de rentabilidad por mezcla cliente-material-complejidad.

---

## 11. Conclusiones

El MVP implementado cumple con un criterio de exito de nivel directivo: provee una base de decision trazable, accionable y medible para gestionar eficiencia, costo y riesgo en manufactura digital.

Desde perspectiva de maestria, el aporte principal no es solo tecnologico. Es de diseno de sistema:

1. conecta estrategia operativa con datos observables
2. traduce variabilidad en indicadores de gestion
3. habilita decisiones jerarquizadas por impacto

La siguiente etapa no requiere reinventar el modelo; requiere institucionalizar su uso, robustecer plataforma y evolucionar hacia analitica predictiva orientada a resultados de negocio.
