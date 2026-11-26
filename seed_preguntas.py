import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from examenes.models import Materia, Pregunta, Opcion

materia, _ = Materia.objects.get_or_create(
    clave='CC-204',
    defaults={
        'nombre': 'Estructuras de Datos y Algoritmos',
        'descripcion': 'Banco oficial de 30 reactivos para evaluación parcial y ordinaria.'
    }
)

reactivos = [
    ('OM', '¿Cuál es la complejidad temporal de acceder a un elemento por índice en un arreglo estático?', [('O(1)', True), ('O(n)', False), ('O(log n)', False), ('O(n^2)', False)]),
    ('OM', '¿Qué notación asintótica representa la cota superior del tiempo de ejecución en el peor caso?', [('Big-O (O)', True), ('Big-Omega (Ω)', False), ('Big-Theta (Θ)', False), ('Little-o (o)', False)]),
    ('OM', '¿Cuál es la complejidad promedio del algoritmo QuickSort?', [('O(n log n)', True), ('O(n^2)', False), ('O(n)', False), ('O(log n)', False)]),
    ('OM', 'La búsqueda binaria requiere que la colección de datos se encuentre:', [('Ordenada previamente', True), ('Almacenada en una lista enlazada', False), ('Con tamaño potencia de 2', False), ('Sin elementos duplicados obligatoriamente', False)]),
    ('OM', '¿Cuál es la complejidad espacial de una recursión lineal de profundidad n sin optimización de cola?', [('O(n)', True), ('O(1)', False), ('O(log n)', False), ('O(n^2)', False)]),
    ('VF', 'Un algoritmo con complejidad O(1) tarda exactamente lo mismo sin importar el tamaño de la entrada n.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'En el análisis asintótico, las constantes multiplicativas se conservan para mayor precisión.', [('Verdadero', False), ('Falso', True)]),
    ('VF', 'MergeSort garantiza una complejidad temporal de O(n log n) incluso en el peor de los casos.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'Un ciclo anidado doble donde ambos recorren de 1 a n tiene complejidad O(n^2).', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'La complejidad O(2^n) crece más lento que O(n^3) para valores grandes de n.', [('Verdadero', False), ('Falso', True)]),

    ('OM', '¿Qué principio rige el funcionamiento de una Pila (Stack)?', [('LIFO (Último en entrar, primero en salir)', True), ('FIFO (Primero en entrar, primero en salir)', False), ('Acceso aleatorio directo', False), ('Prioridad por clave mínima', False)]),
    ('OM', '¿Qué estructura lineal sigue el principio FIFO?', [('Cola (Queue)', True), ('Pila (Stack)', False), ('Árbol AVL', False), ('Tabla Hash', False)]),
    ('OM', 'En una lista simplemente enlazada, ¿qué contiene cada nodo?', [('El dato y una referencia al siguiente nodo', True), ('Solo el dato y su índice numérico', False), ('Referencias al nodo anterior y raíz', False), ('Un arreglo dinámico interno', False)]),
    ('OM', '¿Cuál es la ventaja principal de una lista doblemente enlazada frente a una simple?', [('Permite recorrer la lista en ambos sentidos', True), ('Ocupa la mitad de memoria RAM', False), ('Permite acceso O(1) por índice', False), ('No requiere punteros nulos', False)]),
    ('OM', '¿Qué estructura se utiliza comúnmente para evaluar expresiones en notación postfija (polaca inversa)?', [('Pila (Stack)', True), ('Cola circular', False), ('Grafo dirigido', False), ('Montículo binario', False)]),
    ('VF', 'La operación push inserta un nuevo elemento en el tope de una pila.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'Insertar un elemento al inicio de una lista simplemente enlazada tiene complejidad O(n).', [('Verdadero', False), ('Falso', True)]),
    ('VF', 'Una cola circular evita el desperdicio de espacio en implementaciones basadas en arreglos.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'Intentar extraer un elemento de una pila vacía provoca una condición llamada Underflow.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'Las listas enlazadas almacenan sus nodos en bloques contiguos de memoria física.', [('Verdadero', False), ('Falso', True)]),

    ('OM', 'En un árbol binario de búsqueda (ABB), ¿dónde se ubican los valores menores que la raíz?', [('En el subárbol izquierdo', True), ('En el subárbol derecho', False), ('Siempre en las hojas finales', False), ('En el nivel 0', False)]),
    ('OM', '¿Qué recorrido de un árbol binario de búsqueda devuelve los elementos ordenados de menor a mayor?', [('Inorden (Izquierda - Raíz - Derecha)', True), ('Preorden (Raíz - Izquierda - Derecha)', False), ('Postorden (Izquierda - Derecha - Raíz)', False), ('Recorrido por niveles (BFS)', False)]),
    ('OM', '¿Cuál es la diferencia máxima permitida entre las alturas de los subárboles de un árbol AVL?', [('1', True), ('0', False), ('2', False), ('log n', False)]),
    ('OM', '¿Qué estructura auxiliar utiliza el recorrido en anchura (BFS) sobre un grafo?', [('Cola (Queue)', True), ('Pila (Stack)', False), ('Tabla de símbolos', False), ('Árbol B+', False)]),
    ('OM', '¿Cómo se denomina un nodo de un árbol que no tiene hijos?', [('Nodo hoja', True), ('Nodo raíz', False), ('Nodo ancestro', False), ('Nodo interno', False)]),
    ('VF', 'Todo árbol con n vértices tiene exactamente n - 1 aristas.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'Un grafo no dirigido puede representarse mediante una matriz de adyacencia simétrica.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'El recorrido en profundidad (DFS) utiliza una pila o la pila de llamadas recursivas.', [('Verdadero', True), ('Falso', False)]),
    ('VF', 'El algoritmo de Dijkstra funciona correctamente cuando el grafo contiene aristas con pesos negativos.', [('Verdadero', False), ('Falso', True)]),
    ('VF', 'Un árbol binario completo de altura h tiene como máximo 2^(h+1) - 1 nodos.', [('Verdadero', True), ('Falso', False)]),
]

for tipo, enunciado, opciones in reactivos:
    p, creada = Pregunta.objects.get_or_create(
        materia=materia,
        enunciado=enunciado,
        defaults={'tipo': tipo, 'puntaje': 1.0}
    )
    if creada:
        for texto, correcta in opciones:
            Opcion.objects.create(pregunta=p, texto_opcion=texto, es_correcta=correcta)

print(f"Listo. Total de reactivos activos en el banco: {Pregunta.objects.filter(activa=True).count()}")
