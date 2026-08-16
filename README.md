# Sistema de Riego con Lógica Difusa


Proyecto académico orientado a la automatización de decisiones de riego mediante técnicas de inteligencia artificial, específicamente lógica difusa.


El objetivo del sistema es analizar diferentes variables de entrada relacionadas con las condiciones de una planta o del entorno y generar una decisión de riego utilizando reglas difusas.


## Objetivo del proyecto


Aplicar conceptos de lógica difusa a un problema del mundo real, permitiendo tomar decisiones a partir de variables que no siempre pueden representarse únicamente mediante valores binarios o condiciones estrictas.


El sistema busca modelar situaciones como:


- Nivel de humedad
- Condiciones ambientales
- Necesidad de riego
- Intensidad o cantidad de agua requerida


## Tecnologías utilizadas


- Python
- Lógica difusa
- Inteligencia Artificial
- Modelado de reglas
- Sistemas de inferencia difusa


## Funcionamiento general


El sistema recibe diferentes variables de entrada.


Estas variables son transformadas en conjuntos difusos mediante funciones de pertenencia.


Posteriormente, se aplican reglas de inferencia que permiten determinar el nivel de riego requerido.


El proceso general puede representarse de la siguiente manera:



Variables de entrada
        |
        v
Funciones de pertenencia
        |
        v
Reglas de lógica difusa
        |
        v
Motor de inferencia
        |
        v
Resultado de riego

## Lógica difusa

A diferencia de la lógica tradicional, donde una condición puede ser verdadera o falsa, la lógica difusa permite representar diferentes niveles de pertenencia.

Por ejemplo, un nivel de humedad puede clasificarse parcialmente como:

- Bajo
- Medio
- Alto

Esto permite tomar decisiones más flexibles y cercanas a situaciones reales.

## Reglas de inferencia

El sistema utiliza reglas para relacionar las variables de entrada con la decisión final.

**Ejemplo conceptual:**

- SI humedad ES baja
- ENTONCES riego ES alto

**Otro ejemplo:**

- SI humedad ES media
- ENTONCES riego ES moderado

Las reglas permiten modelar el comportamiento esperado del sistema frente a diferentes condiciones.

## Flujo del sistema

El proceso de decisión sigue varias etapas:

- Recepción de variables de entrada.
- Conversión de los valores en grados de pertenencia.
- Evaluación de las reglas difusas.
- Combinación de los resultados obtenidos.
- Obtención de una salida que representa la necesidad de riego.
  
## Conceptos aplicados

Este proyecto permitió aplicar y fortalecer conocimientos relacionados con:

- Inteligencia Artificial
- Lógica difusa
- Sistemas de inferencia
- Funciones de pertenencia
- Modelado de reglas
- Automatización de decisiones
- Resolución de problemas
- Programación con Python
- Aplicaciones posibles

Este tipo de sistema puede aplicarse a escenarios como:

- Automatización de sistemas de riego
- Agricultura inteligente
- Control de recursos hídricos
- Sistemas de apoyo a la toma de decisiones
- Internet de las cosas
- Automatización de procesos
- Posibles mejoras futuras
- Incorporación de sensores reales de humedad
- Integración con dispositivos IoT
- Registro histórico de variables
- Visualización de resultados mediante gráficos
- Desarrollo de una interfaz web
- Integración con una API
- Comparación con modelos de machine learning
- Despliegue del sistema en la nube
- Automatización del control de una bomba de agua
  
## Autor

Nicholas Pareja

Estudiante de Ingeniería Informática | Software Developer

GitHub: https://github.com/nicholasph05

LinkedIn: https://www.linkedin.com/in/nicholas-pareja-4316a718a/
