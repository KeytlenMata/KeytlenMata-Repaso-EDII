# KeytlenMata-Repaso-EDII

# 📦 Sistema de Gestión de Inventario Académico

Aplicación de consola que implementa y coordina **5 estructuras de datos fundamentales** para administrar un inventario de productos y pedidos de clientes.

## 🛠️ Tecnologías
- Python 3.10+
- Tipado estático (`typing`)
- Programación Orientada a Objetos

## 📐 Estructuras Implementadas
| Estructura | Responsabilidad | Complejidad Clave |
|------------|----------------|-------------------|
| `Arreglos` | Carga inicial y ordenamiento (nombre/precio) | `O(n log n)` |
| `Lista Enlazada` | CRUD dinámico y búsqueda lineal por código | Inserción/Elim: `O(1)` |
| `Pila` | Historial de últimas 10 operaciones + `undo` | Push/Pop: `O(1)` |
| `Cola` | Gestión FIFO de pedidos de clientes | Enqueue/Dequeue: `O(1)` |
| `ABB` | Búsqueda eficiente y recorrido inorden ordenado | Búsqueda: `O(log n)` promedio |

## 🚀 Cómo Ejecutar
1. Clona el repositorio:
   ```bash
   git clone 
   cd inventario-ED
