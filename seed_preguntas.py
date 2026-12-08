import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from examenes.models import Materia, Pregunta, Opcion, Examen, ExamenPregunta

# Limpiar datos anteriores para dejar únicamente la materia de Minería de Datos
ExamenPregunta.objects.all().delete()
Examen.objects.all().delete()
Opcion.objects.all().delete()
Pregunta.objects.all().delete()
Materia.objects.all().delete()

materia = Materia.objects.create(
    clave='CC-308',
    nombre='Minería de Datos',
    descripcion='Banco oficial de 50 reactivos (40 de opción múltiple y 10 de verdadero/falso) sobre preprocesamiento, clasificación, agrupamiento y reglas de asociación.'
)

reactivos = [
    # --- 40 PREGUNTAS DE OPCIÓN MÚLTIPLE (OM) — NIVEL FÁCIL Y MEDIO ---
    ('OM', '¿Cuál es el orden correcto de las fases principales en el proceso KDD (Knowledge Discovery in Databases)?', [
        ('Selección, Preprocesamiento, Transformación, Minería de Datos e Interpretación/Evaluación', True),
        ('Minería de Datos, Selección, Transformación, Almacenamiento y Limpieza', False),
        ('Transformación, Evaluación, Selección, Visualización y Recolección', False),
        ('Preprocesamiento, Modelado, Despliegue, Selección y Limpieza', False),
    ]),
    ('OM', '¿Qué técnica de preprocesamiento ajusta los valores numéricos de un atributo para que queden dentro del rango [0, 1]?', [
        ('Normalización Min-Max', True),
        ('Discretización por intervalos', False),
        ('Reducción de dimensionalidad por PCA', False),
        ('Imputación por moda', False),
    ]),
    ('OM', 'En la evaluación de un clasificador binario, ¿qué métrica representa la proporción de verdaderos positivos respecto a todos los casos que realmente son positivos?', [
        ('Sensibilidad (Recall)', True),
        ('Precisión (Precision)', False),
        ('Especificidad (Specificity)', False),
        ('Exactitud (Accuracy)', False),
    ]),
    ('OM', '¿Qué algoritmo de reglas de asociación utiliza la propiedad antimonótona para podar conjuntos de ítems frecuentes?', [
        ('Apriori', True),
        ('K-Means', False),
        ('DBSCAN', False),
        ('Naive Bayes', False),
    ]),
    ('OM', 'En el contexto de reglas de asociación (X -> Y), ¿qué mide la métrica de Confianza (Confidence)?', [
        ('La probabilidad condicional P(Y|X) de que ocurra Y dado que ocurrió X', True),
        ('La frecuencia total con la que aparecen X e Y juntos en toda la base de datos', False),
        ('El grado de independencia estadística entre X e Y', False),
        ('El número total de transacciones que no contienen X', False),
    ]),
    ('OM', '¿Cuál es la principal desventaja del algoritmo de agrupamiento K-Means?', [
        ('Requiere especificar de antemano el número k de clústeres y es sensible a valores atípicos', True),
        ('Solo funciona con variables categóricas y texto no estructurado', False),
        ('Tiene complejidad exponencial respecto al número de instancias', False),
        ('No puede trabajar en espacios de más de dos dimensiones', False),
    ]),
    ('OM', '¿Qué criterio utilizan algoritmos como ID3 o C4.5 para seleccionar el mejor atributo de división en un árbol de decisión?', [
        ('Ganancia de información basada en entropía', True),
        ('Distancia euclidiana mínima al centroide', False),
        ('Coeficiente de correlación de Pearson', False),
        ('Suma de errores cuadráticos residuales', False),
    ]),
    ('OM', '¿Qué técnica de validación divide el conjunto de datos en k subconjuntos iguales para entrenar y evaluar el modelo k veces?', [
        ('Validación cruzada (k-fold Cross-Validation)', True),
        ('Muestreo estratificado simple (Hold-out)', False),
        ('Análisis de componentes principales (PCA)', False),
        ('Poda por costo-complejidad', False),
    ]),
    ('OM', '¿Qué fenómeno ocurre cuando un modelo aprende excesivamente el ruido y los detalles del conjunto de entrenamiento, perdiendo capacidad de generalización?', [
        ('Sobreajuste (Overfitting)', True),
        ('Subajuste (Underfitting)', False),
        ('Multicolinealidad', False),
        ('Maldición de la dimensionalidad', False),
    ]),
    ('OM', '¿Qué algoritmo de agrupamiento basado en densidad permite descubrir clústeres de forma arbitraria e identificar ruido (outliers)?', [
        ('DBSCAN', True),
        ('K-Means', False),
        ('Regresión Logística', False),
        ('Perceptrón Multicapa', False),
    ]),
    ('OM', '¿Cuál es el objetivo principal del Análisis de Componentes Principales (PCA)?', [
        ('Reducir la dimensionalidad proyectando los datos sobre los ejes de máxima varianza', True),
        ('Clasificar instancias mediante hiperplanos de margen máximo', False),
        ('Generar reglas de asociación de alta confianza', False),
        ('Imputar valores faltantes mediante vecinos más cercanos', False),
    ]),
    ('OM', 'En una regla de asociación X -> Y, un valor de Lift (Elevación) igual a 1 indica que:', [
        ('X e Y son estadísticamente independientes entre sí', True),
        ('X implica a Y con 100% de certeza', False),
        ('X e Y nunca aparecen juntos en una transacción', False),
        ('La regla tiene el soporte máximo posible', False),
    ]),
    ('OM', '¿Qué modelo probabilístico de clasificación asume independencia condicional entre todos los atributos predictivos dada la clase?', [
        ('Naive Bayes', True),
        ('Máquinas de Soporte Vectorial (SVM)', False),
        ('Árboles CART', False),
        ('Random Forest', False),
    ]),
    ('OM', '¿Cuál es el propósito del truco del Kernel (Kernel Trick) en las Máquinas de Soporte Vectorial (SVM)?', [
        ('Mapear datos no linealmente separables a un espacio de mayor dimensión sin calcular explícitamente las coordenadas', True),
        ('Eliminar automáticamente atributos redundantes antes del entrenamiento', False),
        ('Reducir el número de iteraciones del descenso de gradiente a una sola', False),
        ('Convertir variables numéricas en variables binarias (One-Hot Encoding)', False),
    ]),
    ('OM', '¿Qué técnica de aprendizaje ensamblado entrena múltiples árboles de decisión sobre muestras bootstrap y subconjuntos aleatorios de características?', [
        ('Random Forest (Bosques Aleatorios)', True),
        ('K-Vecinos Más Cercanos (KNN)', False),
        ('Agrupamiento Jerárquico Aglomerativo', False),
        ('Regresión Lineal Múltiple', False),
    ]),
    ('OM', '¿Qué tipo de aprendizaje utiliza datos etiquetados con la respuesta esperada para entrenar un modelo?', [
        ('Aprendizaje supervisado', True),
        ('Aprendizaje no supervisado', False),
        ('Agrupamiento jerárquico', False),
        ('Minería de reglas de asociación', False),
    ]),
    ('OM', '¿Cuál es el objetivo principal de la fase de limpieza de datos en minería de datos?', [
        ('Detectar y corregir valores faltantes, duplicados o inconsistentes', True),
        ('Entrenar la red neuronal con la mayor cantidad de capas posible', False),
        ('Comprimir las imágenes almacenadas en la base de datos', False),
        ('Crear gráficas finales para presentar al cliente sin revisar los datos', False),
    ]),
    ('OM', '¿Cómo se clasifica una variable que representa categorías sin un orden natural, como el color favorito o la ciudad de origen?', [
        ('Variable categórica nominal', True),
        ('Variable categórica ordinal', False),
        ('Variable numérica continua', False),
        ('Variable numérica de razón', False),
    ]),
    ('OM', '¿Qué técnica convierte una variable categórica en varias columnas binarias (con valores 0 y 1) para usarla en modelos numéricos?', [
        ('One-Hot Encoding (codificación binaria)', True),
        ('Normalización Min-Max', False),
        ('Validación cruzada', False),
        ('Poda del árbol', False),
    ]),
    ('OM', '¿Qué gráfico estadístico muestra la mediana, los cuartiles y permite identificar fácilmente valores atípicos en una variable numérica?', [
        ('Diagrama de caja y bigotes (Boxplot)', True),
        ('Gráfico de pastel', False),
        ('Dendrograma', False),
        ('Matriz de confusión', False),
    ]),
    ('OM', 'En un árbol de decisión para clasificación, ¿qué representan los nodos hoja (nodos terminales)?', [
        ('La clase o decisión final asignada a una instancia', True),
        ('El atributo con mayor número de valores nulos', False),
        ('El punto de inicio donde entra todo el conjunto de datos', False),
        ('Los registros que fueron eliminados durante la limpieza', False),
    ]),
    ('OM', '¿Por qué se divide un conjunto de datos en entrenamiento (train) y prueba (test)?', [
        ('Para evaluar qué tan bien generaliza el modelo con datos que no vio al entrenarse', True),
        ('Para duplicar el tamaño original de la base de datos', False),
        ('Para evitar realizar el preprocesamiento en la mitad de los registros', False),
        ('Porque los algoritmos solo aceptan leer una parte del archivo', False),
    ]),
    ('OM', '¿Qué algoritmo clasifica una nueva instancia asignándole la clase más frecuente entre los k ejemplos más cercanos a ella?', [
        ('K-Vecinos Más Cercanos (KNN)', True),
        ('Apriori', False),
        ('Regresión Lineal', False),
        ('Análisis de Componentes Principales (PCA)', False),
    ]),
    ('OM', '¿Qué medida estadística indica la fuerza y dirección de la relación lineal entre dos variables numéricas en un rango de -1 a 1?', [
        ('Coeficiente de correlación de Pearson', True),
        ('Índice de Gini', False),
        ('Soporte (Support)', False),
        ('Entropía de Shannon', False),
    ]),
    ('OM', '¿Qué tipo de información se analiza principalmente en la minería de texto (Text Mining)?', [
        ('Documentos y lenguaje natural no estructurado', True),
        ('Únicamente tablas relacionales con llaves foráneas', False),
        ('Señales de audio sin transcripción', False),
        ('Coordenadas geográficas de sensores GPS exclusivamente', False),
    ]),
    ('OM', '¿Qué nombre recibe el subconjunto de datos que se utiliza directamente para ajustar los parámetros de un modelo?', [
        ('Conjunto de entrenamiento (Training Set)', True),
        ('Conjunto de despliegue (Deployment Set)', False),
        ('Diccionario de metadatos', False),
        ('Registro de transacciones externas', False),
    ]),
    ('OM', '¿Cuál de las siguientes técnicas permite manejar valores faltantes en un atributo numérico sin eliminar toda la fila?', [
        ('Imputación por media o mediana', True),
        ('Eliminación completa de la base de datos', False),
        ('Agrupamiento por densidad', False),
        ('Codificación de texto en ASCII', False),
    ]),
    ('OM', 'En una matriz de confusión, ¿qué representa un Verdadero Negativo (TN)?', [
        ('Un caso realmente negativo que el modelo predijo correctamente como negativo', True),
        ('Un caso realmente positivo que el modelo predijo como negativo', False),
        ('Un caso realmente negativo que el modelo predijo como positivo', False),
        ('Un dato faltante descartado antes de la evaluación', False),
    ]),
    ('OM', '¿Qué tarea de minería de datos tiene como objetivo predecir un valor numérico continuo, como el precio de una vivienda?', [
        ('Regresión', True),
        ('Agrupamiento (Clustering)', False),
        ('Reglas de asociación', False),
        ('Clasificación binaria', False),
    ]),
    ('OM', '¿Cuál es la diferencia principal entre clasificación y agrupamiento (clustering)?', [
        ('La clasificación usa clases conocidas previamente y el agrupamiento descubre grupos sin etiquetas', True),
        ('El agrupamiento solo trabaja con texto y la clasificación solo con imágenes', False),
        ('La clasificación no necesita datos históricos y el agrupamiento sí', False),
        ('No existe ninguna diferencia, ambos términos son sinónimos', False),
    ]),
    ('OM', '¿Qué representa el parámetro k en el algoritmo de agrupamiento K-Means?', [
        ('El número de clústeres o grupos que se desea formar', True),
        ('La cantidad máxima de atributos permitidos por fila', False),
        ('El porcentaje de datos faltantes tolerados en el archivo', False),
        ('El número de capas ocultas del modelo', False),
    ]),
    ('OM', '¿En qué fase de la metodología CRISP-DM se integran, limpian y transforman los datos antes de entrenar los modelos?', [
        ('Preparación de los datos', True),
        ('Despliegue', False),
        ('Comprensión del negocio', False),
        ('Evaluación final', False),
    ]),
    ('OM', 'En un conjunto de datos tabular usado en minería de datos, ¿qué representa normalmente cada columna?', [
        ('Un atributo o característica de las observaciones', True),
        ('Una iteración del algoritmo de entrenamiento', False),
        ('Un archivo independiente en el servidor', False),
        ('El resultado final de la validación cruzada', False),
    ]),
    ('OM', '¿Cuál de los siguientes es un ejemplo clásico de aplicación de reglas de asociación?', [
        ('Identificar productos que los clientes suelen comprar juntos en un supermercado', True),
        ('Predecir la temperatura exacta de mañana en grados Celsius', False),
        ('Ordenar alfabéticamente una lista de nombres', False),
        ('Calcular el promedio de calificaciones de un grupo', False),
    ]),
    ('OM', '¿Qué medida estadística indica el valor que aparece con mayor frecuencia en un conjunto de datos?', [
        ('Moda', True),
        ('Varianza', False),
        ('Desviación estándar', False),
        ('Rango intercuartílico', False),
    ]),
    ('OM', '¿Qué gráfica se utiliza comúnmente para visualizar la distribución de frecuencias de una variable numérica agrupada en intervalos?', [
        ('Histograma', True),
        ('Dendrograma', False),
        ('Mapa de red neuronal', False),
        ('Árbol binario de búsqueda', False),
    ]),
    ('OM', '¿Qué técnica busca elegir únicamente los atributos más relevantes y descartar los irrelevantes o redundantes antes de modelar?', [
        ('Selección de características (Feature Selection)', True),
        ('Sobreajuste controlado', False),
        ('Aumento de ruido sintético', False),
        ('Duplicación de registros', False),
    ]),
    ('OM', '¿Qué gráfica de dos ejes permite observar visualmente la relación o tendencia entre dos variables numéricas?', [
        ('Gráfico de dispersión (Scatter Plot)', True),
        ('Gráfico de pastel (Pie Chart)', False),
        ('Tabla de frecuencias simples', False),
        ('Diagrama de flujo', False),
    ]),
    ('OM', '¿Qué significa que un conjunto de datos de clasificación tenga clases desbalanceadas?', [
        ('Que una clase tiene muchos más ejemplos que otra dentro del conjunto de datos', True),
        ('Que las columnas tienen nombres con distinta longitud', False),
        ('Que los datos están ordenados de mayor a menor', False),
        ('Que el archivo supera el tamaño de un megabyte', False),
    ]),
    ('OM', '¿Cuál es una aplicación típica de la detección de anomalías (outliers) en minería de datos?', [
        ('Identificar transacciones bancarias fraudulentas o inusuales', True),
        ('Calcular la suma total de ventas del mes', False),
        ('Convertir texto de minúsculas a mayúsculas', False),
        ('Crear copias de respaldo de una base de datos', False),
    ]),

    # --- 10 PREGUNTAS DE VERDADERO / FALSO (VF) — NIVEL FÁCIL Y MEDIO ---
    ('VF', 'La limpieza de datos suele consumir la mayor parte del tiempo en un proyecto real de minería de datos.', [
        ('Verdadero', True),
        ('Falso', False),
    ]),
    ('VF', 'El agrupamiento (clustering) es una técnica de aprendizaje supervisado porque requiere etiquetas de clase conocidas.', [
        ('Verdadero', False),
        ('Falso', True),
    ]),
    ('VF', 'En una matriz de confusión, la diagonal principal contiene las predicciones realizadas correctamente por el modelo.', [
        ('Verdadero', True),
        ('Falso', False),
    ]),
    ('VF', 'La exactitud (Accuracy) es siempre la mejor métrica para evaluar modelos entrenados con clases altamente desbalanceadas.', [
        ('Verdadero', False),
        ('Falso', True),
    ]),
    ('VF', 'Un valor atípico (outlier) es una observación que se desvía significativamente del resto de los datos del conjunto.', [
        ('Verdadero', True),
        ('Falso', False),
    ]),
    ('VF', 'Un falso positivo ocurre cuando el modelo predice un caso como negativo pero en realidad era positivo.', [
        ('Verdadero', False),
        ('Falso', True),
    ]),
    ('VF', 'En el análisis de la cesta de la compra (Market Basket Analysis), el soporte mide la frecuencia de aparición de un conjunto de ítems.', [
        ('Verdadero', True),
        ('Falso', False),
    ]),
    ('VF', 'La poda (pruning) en un árbol de decisión ayuda a reducir el sobreajuste y mejorar la generalización del modelo.', [
        ('Verdadero', True),
        ('Falso', False),
    ]),
    ('VF', 'La regresión lineal se utiliza principalmente para predecir variables objetivo de tipo categórico nominal.', [
        ('Verdadero', False),
        ('Falso', True),
    ]),
    ('VF', 'La metodología CRISP-DM contempla una fase específica de comprensión del negocio antes de preparar los datos.', [
        ('Verdadero', True),
        ('Falso', False),
    ]),
]

for tipo, enunciado, opciones in reactivos:
    p = Pregunta.objects.create(
        materia=materia,
        tipo=tipo,
        enunciado=enunciado,
        puntaje=1.0,
        activa=True
    )
    for texto, correcta in opciones:
        Opcion.objects.create(pregunta=p, texto_opcion=texto, es_correcta=correcta)

print(f"Materia configurada: {materia.clave} - {materia.nombre}")
print(f"Total de reactivos de Minería de Datos cargados: {Pregunta.objects.filter(activa=True).count()}")
print(f"  - Opción múltiple (OM): {Pregunta.objects.filter(activa=True, tipo='OM').count()}")
print(f"  - Verdadero / Falso (VF): {Pregunta.objects.filter(activa=True, tipo='VF').count()}")
