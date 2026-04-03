"""
Sistema de Gestión de Inventario con Estructuras de Datos
Por: Keytlen Mata

"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
import sys

# ==========================================
# 1. MODELOS DE DATOS
# ==========================================
@dataclass
class Producto:
    codigo: str
    nombre: str
    cantidad: int
    precio: float

    def to_dict(self) -> Dict[str, Any]:
        return {"codigo": self.codigo, "nombre": self.nombre, "cantidad": self.cantidad, "precio": self.precio}

    def __repr__(self):
        return f"[{self.codigo}] {self.nombre} | Cant: {self.cantidad} | ${self.precio:.2f}"

@dataclass
class Pedido:
    cliente_id: str
    productos_codigos: List[str]
    estado: str = "PENDIENTE"
    fecha: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))

    def __repr__(self):
        return f"Pedido({self.cliente_id}) | Estado: {self.estado} | Prods: {self.productos_codigos}"

# ==========================================
# 2. ESTRUCTURAS DE DATOS
# ==========================================

# --- ARREGLOS ---
class GestorArreglos:
    """Maneja el listado inicial estático y funciones de ordenamiento."""
    def __init__(self):
        self.productos: List[Producto] = []

    def cargar_inicial(self, lista: List[Producto]):
        self.productos = lista.copy()

    def ordenar_alfabeticamente(self):
        self.productos.sort(key=lambda p: p.nombre)

    def ordenar_por_precio(self, ascendente: bool = True):
        self.productos.sort(key=lambda p: p.precio, reverse=not ascendente)

    def obtener_todos(self) -> List[Producto]:
        return self.productos.copy()

# --- LISTA ENLAZADA ---
class Nodo:
    def __init__(self, producto: Producto):
        self.producto = producto
        self.siguiente: Optional['Nodo'] = None

class ListaEnlazada:
    """CRUD dinámico con búsqueda lineal por código."""
    def __init__(self):
        self.cabeza: Optional[Nodo] = None

    def agregar(self, prod: Producto):
        nuevo = Nodo(prod)
        nuevo.siguiente = self.cabeza
        self.cabeza = nuevo

    def eliminar(self, codigo: str) -> Optional[Producto]:
        actual, anterior = self.cabeza, None
        while actual:
            if actual.producto.codigo == codigo:
                if anterior:
                    anterior.siguiente = actual.siguiente
                else:
                    self.cabeza = actual.siguiente
                return actual.producto
            anterior, actual = actual, actual.siguiente
        return None

    def buscar_por_codigo(self, codigo: str) -> Optional[Producto]:
        actual = self.cabeza
        while actual:
            if actual.producto.codigo == codigo:
                return actual.producto
            actual = actual.siguiente
        return None

    def obtener_todos(self) -> List[Producto]:
        res, actual = [], self.cabeza
        while actual:
            res.append(actual.producto)
            actual = actual.siguiente
        return res

# --- PILA (HISTORIAL) ---
class PilaHistorial:
    """Registra las últimas 10 operaciones y permite deshacer (LIFO)."""
    def __init__(self, max_ops: int = 10):
        self.pila: List[Dict[str, Any]] = []
        self.max_ops = max_ops

    def registrar(self, tipo: str, producto: Producto, estado_previo: Optional[Dict] = None):
        op = {"tipo": tipo, "producto": producto, "estado_previo": estado_previo}
        if len(self.pila) >= self.max_ops:
            self.pila.pop(0)  # Mantener límite estricto
        self.pila.append(op)

    def deshacer(self) -> Optional[Dict[str, Any]]:
        return self.pila.pop() if self.pila else None

# --- COLA (PEDIDOS) ---
class ColaPedidos:
    """Gestión FIFO de pedidos de clientes."""
    def __init__(self):
        self.cola: List[Pedido] = []

    def encolar(self, pedido: Pedido):
        self.cola.append(pedido)

    def atender(self) -> Optional[Pedido]:
        return self.cola.pop(0) if self.cola else None

    def ver_fila(self) -> List[Pedido]:
        return self.cola.copy()

# --- ÁRBOL BINARIO DE BÚSQUEDA (ABB) ---
class NodoABB:
    def __init__(self, producto: Producto):
        self.producto = producto
        self.izq: Optional['NodoABB'] = None
        self.der: Optional['NodoABB'] = None

class ABBProductos:
    """Inserta, busca y recorre productos ordenados por código o nombre."""
    def __init__(self, clave_orden: str = "codigo"):
        self.raiz: Optional[NodoABB] = None
        self.clave = clave_orden

    def _valor(self, p: Producto) -> str:
        return getattr(p, self.clave).lower()

    def insertar(self, prod: Producto):
        self.raiz = self._insertar_rec(self.raiz, prod)

    def _insertar_rec(self, nodo: Optional[NodoABB], prod: Producto) -> NodoABB:
        if not nodo:
            return NodoABB(prod)
        if self._valor(prod) < self._valor(nodo.producto):
            nodo.izq = self._insertar_rec(nodo.izq, prod)
        else:
            nodo.der = self._insertar_rec(nodo.der, prod)
        return nodo

    def buscar(self, valor_clave: str) -> Optional[Producto]:
        return self._buscar_rec(self.raiz, valor_clave.lower())

    def _buscar_rec(self, nodo: Optional[NodoABB], valor: str) -> Optional[Producto]:
        if not nodo: return None
        v = self._valor(nodo.producto)
        if valor == v: return nodo.producto
        if valor < v: return self._buscar_rec(nodo.izq, valor)
        return self._buscar_rec(nodo.der, valor)

    def recorrido_inorden(self) -> List[Producto]:
        resultado = []
        self._inorden_rec(self.raiz, resultado)
        return resultado

    def _inorden_rec(self, nodo: Optional[NodoABB], lista: List[Producto]):
        if nodo:
            self._inorden_rec(nodo.izq, lista)
            lista.append(nodo.producto)
            self._inorden_rec(nodo.der, lista)

# ==========================================
# 3. SISTEMA COORDINADOR & INTERFAZ
# ==========================================
class SistemaInventario:
    def __init__(self):
        self.array_mgr = GestorArreglos()
        self.lista = ListaEnlazada()
        self.historial = PilaHistorial(max_ops=10)
        self.cola_pedidos = ColaPedidos()
        self.arbol = ABBProductos(clave_orden="codigo")

    def inicializar(self, productos_base: List[Producto]):
        self.array_mgr.cargar_inicial(productos_base)
        for p in productos_base:
            self.lista.agregar(p)
            self.arbol.insertar(p)

    def agregar_producto(self, p: Producto):
        self.lista.agregar(p)
        self.arbol.insertar(p)
        self.historial.registrar("AGREGAR", p)

    def eliminar_producto(self, codigo: str) -> bool:
        prod = self.lista.buscar_por_codigo(codigo)
        if prod:
            self.lista.eliminar(codigo)
            self.historial.registrar("ELIMINAR", prod)
            return True
        return False

    def editar_producto(self, codigo: str, nuevos_datos: Dict[str, Any]) -> bool:
        prod = self.lista.buscar_por_codigo(codigo)
        if not prod: return False
        estado_previo = prod.to_dict()
        for k, v in nuevos_datos.items():
            setattr(prod, k, v)
        self.historial.registrar("EDITAR", prod, estado_previo)
        return True

    def deshacer_ultima(self) -> str:
        op = self.historial.deshacer()
        if not op: return "⚠️ No hay operaciones para deshacer."
        tipo, prod, estado = op["tipo"], op["producto"], op["estado_previo"]
        if tipo == "AGREGAR":
            self.lista.eliminar(prod.codigo)
        elif tipo == "ELIMINAR":
            self.lista.agregar(prod)
            self.arbol.insertar(prod)
        elif tipo == "EDITAR" and estado:
            self.editar_producto(prod.codigo, estado)
        return f"✅ Deshecho: {tipo} de {prod.codigo}"

    def encolar_pedido(self, cliente_id: str, codigos: List[str]):
        self.cola_pedidos.encolar(Pedido(cliente_id, codigos))

    def atender_siguiente_pedido(self) -> Optional[Pedido]:
        return self.cola_pedidos.atender()

# ==========================================
# 4. INTERFAZ DE CONSOLA
# ==========================================
def imprimir_menu():
    print("\n" + "="*50)
    print("📦 SISTEMA DE INVENTARIO ACADÉMICO")
    print("="*50)
    print("1. Ver productos (Arreglo / Lista / ABB Inorden)")
    print("2. Ordenar arreglo (Nombre / Precio)")
    print("3. Agregar producto")
    print("4. Eliminar producto")
    print("5. Editar producto")
    print("6. Buscar por código (Lista / ABB)")
    print("7. Encolar pedido de cliente")
    print("8. Atender siguiente pedido (Cola)")
    print("9. Deshacer última operación (Pila)")
    print("0. Salir")
    return input("👉 Opción: ")

def main():
    sistema = SistemaInventario()
    
    # Datos iniciales de prueba
    iniciales = [
        Producto("P001", "Teclado Mecánico", 50, 45.0),
        Producto("P002", "Monitor 24\"", 30, 120.0),
        Producto("P003", "Mouse Ergonómico", 100, 25.0),
        Producto("P004", "Laptop Gamer", 15, 950.0)
    ]
    sistema.inicializar(iniciales)

    print("✅ Sistema inicializado con 4 productos de prueba.")

    while True:
        try:
            op = imprimir_menu()
            if op == "1":
                print("\n📋 ARREGLO (Orden actual):")
                for p in sistema.array_mgr.obtener_todos(): print(p)
                print("\n🔗 LISTA ENLAZADA:")
                for p in sistema.lista.obtener_todos(): print(p)
                print("\n🌳 ABB INORDEN:")
                for p in sistema.arbol.recorrido_inorden(): print(p)
            elif op == "2":
                tipo = input("Ordenar por: (1) Nombre, (2) Precio: ")
                if tipo == "1": sistema.array_mgr.ordenar_alfabeticamente()
                else: sistema.array_mgr.ordenar_por_precio()
                print("✅ Arreglo reordenado.")
            elif op == "3":
                cod = input("Código: ").upper()
                nom = input("Nombre: ")
                cant = int(input("Cantidad: "))
                precio = float(input("Precio: "))
                sistema.agregar_producto(Producto(cod, nom, cant, precio))
                print("✅ Producto agregado.")
            elif op == "4":
                cod = input("Código a eliminar: ").upper()
                if sistema.eliminar_producto(cod): print("✅ Eliminado.")
                else: print("❌ No encontrado.")
            elif op == "5":
                cod = input("Código a editar: ").upper()
                cant = int(input("Nueva cantidad: "))
                precio = float(input("Nuevo precio: "))
                if sistema.editar_producto(cod, {"cantidad": cant, "precio": precio}):
                    print("✅ Editado y registrado en historial.")
                else: print("❌ No encontrado.")
            elif op == "6":
                cod = input("Buscar código: ").upper()
                print("Lista:", sistema.lista.buscar_por_codigo(cod))
                print("ABB:   ", sistema.arbol.buscar(cod))
            elif op == "7":
                cid = input("ID Cliente: ")
                codigos = input("Códigos solicitados (separados por coma): ").replace(" ", "").split(",")
                sistema.encolar_pedido(cid, codigos)
                print("✅ Pedido encolado.")
            elif op == "8":
                ped = sistema.atender_siguiente_pedido()
                print("📦 Pedido atendido:" if ped else "📭 No hay pedidos.")
                if ped: print(ped)
            elif op == "9":
                print(sistema.deshacer_ultima())
            elif op == "0":
                print("👋 Saliendo...")
                sys.exit()
            else:
                print("⚠️ Opción inválida.")
            input("\nPresiona Enter para continuar...")
        except ValueError:
            print("❌ Entrada numérica inválida.")
        except Exception as e:
            print(f"💥 Error inesperado: {e}")

if __name__ == "__main__":
    main()