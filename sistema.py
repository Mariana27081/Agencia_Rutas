import datetime
from flask import Flask, jsonify, request

# Inicializamos la aplicación Flask
app = Flask(__name__)

# =================================================================
# 1. ENTIDADES DEL SISTEMA (CLASES BASE)
# =================================================================

class PaqueteTuristico:
    def __init__(self, codigo, nombre, destino, duracion, precio_base, descripcion, disponibilidad=True):
        self.codigo = codigo
        self.nombre = nombre
        self.destino = destino
        self.duracion = duracion  # Número de días
        self.precio_base = precio_base
        self.descripcion = descripcion
        self.disponibilidad = disponibilidad  # True o False

    def __str__(self):
        estado = "Disponible" if self.disponibilidad else "No Disponible"
        return f"[{self.codigo}] {self.nombre} - {self.destino} ({self.duracion} días) - ${self.precio_base} | {estado}"


class Cliente:
    def __init__(self, identificacion, nombre_completo, correo, telefono, direccion):
        self.identificacion = identificacion
        self.nombre_completo = nombre_completo
        self.correo = correo
        self.telefono = telefono
        self.direccion = direccion

    def __str__(self):
        return f"{self.nombre_completo} (ID: {self.identificacion})"


class Reserva:
    def __init__(self, numero_reserva, cliente, paquete, fecha_reserva, cantidad_personas, estado="Pendiente"):
        self.numero_reserva = numero_reserva
        self.cliente = cliente            # Objeto Cliente completo
        self.paquete = paquete            # Objeto PaqueteTuristico completo
        self.fecha_reserva = fecha_reserva
        self.cantidad_personas = cantidad_personas
        self.estado = estado              # Puede ser: Confirmada, Pendiente, Cancelada

    def __str__(self):
        return f"Reserva N°{self.numero_reserva} | Cliente: {self.cliente.nombre_completo} | Paquete: {self.paquete.nombre} | Estado: {self.estado}"


# =================================================================
# 2. LOGICA DE NEGOCIO (EL CEREBRO DEL SISTEMA)
# =================================================================

class AgenciaViajes:
    def __init__(self):
        self.paquetes = []
        self.clientes = []
        self.reservas = []

    # -------------------------------------------------------------
    # CRUD: PAQUETES TURÍSTICOS
    # -------------------------------------------------------------
    def crear_paquete(self, paquete):
        self.paquetes.append(paquete)
        print(f"✔️ Paquete '{[paquete.codigo]} {paquete.nombre}' creado exitosamente.")

    def consultar_paquetes(self, destino=None, precio_min=0, precio_max=float('inf')):
        resultados = []
        for p in self.paquetes:
            if p.disponibilidad:
                if destino and destino.lower() != p.destino.lower():
                    continue
                if precio_min <= p.precio_base <= precio_max:
                    resultados.append(p)
        return resultados

    def actualizar_paquete(self, codigo, nuevo_precio=None, nueva_disponibilidad=None, nueva_descripcion=None):
        for p in self.paquetes:
            if p.codigo == codigo:
                if nuevo_precio is not None:
                    p.precio_base = nuevo_precio
                if nueva_disponibilidad is not None:
                    p.disponibilidad = nueva_disponibilidad
                if nueva_descripcion is not None:
                    p.descripcion = nueva_descripcion
                print(f"✔️ Paquete {codigo} actualizado correctamente.")
                return True
        print(f"❌ Error: No se encontró ningún paquete con el código {codigo}.")
        return False

    def eliminar_paquete(self, codigo):
        # Regla de negocio: Validar que no tenga reservas activas (Confirmadas o Pendientes)
        for r in self.reservas:
            if r.paquete.codigo == codigo and r.estado in ["Confirmada", "Pendiente"]:
                print(f"❌ ERROR DE NEGOCIO: No se puede eliminar el paquete {codigo} porque tiene reservas activas.")
                return False

        for p in self.paquetes:
            if p.codigo == codigo:
                self.paquetes.remove(p)
                print(f"🗑️ Paquete {codigo} eliminado del sistema.")
                return True
        print(f"❌ Error: Paquete {codigo} no encontrado.")
        return False

    # -------------------------------------------------------------
    # GESTIÓN DE RESERVAS
    # -------------------------------------------------------------
    def registrar_reserva(self, numero_reserva, cliente, paquete, fecha_reserva, cantidad_personas):
        if not paquete.disponibilidad:
            print(f"❌ Error: El paquete '{paquete.nombre}' no está disponible para reservas.")
            return None
        
        nueva_reserva = Reserva(numero_reserva, cliente, paquete, fecha_reserva, cantidad_personas)
        self.reservas.append(nueva_reserva)
        print(f"✔️ {[nueva_reserva]}")
        return nueva_reserva

    def cancelar_reserva(self, numero_reserva):
        for r in self.reservas:
            if r.numero_reserva == numero_reserva:
                r.estado = "Cancelada"
                print(f"🔴 Reserva N°{numero_reserva} ha sido CANCELADA.")
                return True
        print(f"❌ Error: Reserva N°{numero_reserva} no encontrada.")
        return False

    def confirmar_reserva(self, numero_reserva):
        for r in self.reservas:
            if r.numero_reserva == numero_reserva:
                r.estado = "Confirmada"
                print(f"✔️ Reserva N°{numero_reserva} ha sido CONFIRMADA.")
                return True
        print(f"❌ Error: Reserva N°{numero_reserva} no encontrada.")
        return False


# =================================================================
# 3. INSTANCIACIÓN GLOBALES PARA COMPARTIR DATOS
# =================================================================
agencia = AgenciaViajes()

# Creamos algunos datos por defecto para que el sistema no empiece vacío
cliente1 = Cliente("102030", "Juan Pérez", "juan@email.com", "555-1234", "Calle 10 #45")
cliente2 = Cliente("405060", "María López", "maria@email.com", "555-5678", "Av. Siempre Viva")

paquete_cancun = PaqueteTuristico("P001", "Verano Espectacular", "Cancún", 5, 1200, "Todo incluido")
paquete_roma = PaqueteTuristico("P002", "Europa Histórica", "Roma", 7, 2500, "Tour guiado por el Coliseo")

agencia.crear_paquete(paquete_cancun)
agencia.crear_paquete(paquete_roma)


# =================================================================
# 4. SCRIPT DE PRUEBAS AUTOMATIZADAS POR CONSOLA
# =================================================================
print("\n==================================================")
print(" INICIANDO PRUEBAS - AGENCIA 'RUTAS DEL MUNDO'")
print("==================================================\n")

print("--- 🧪 PRUEBA 1: Flujo de Paquete (Crear, Consultar, Modificar) ---")
print(f"🔍 Buscando paquetes disponibles para 'Cancún' entre $1000 y $1500:")
disponibles = agencia.consultar_paquetes(destino="Cancún", precio_min=1000, precio_max=1500)
for p in disponibles:
    print(f"    -> Encontrado: {p}")

print(f"\n🔄 Modificando el precio del paquete P001 a $1350...")
agencia.actualizar_paquete("P001", nuevo_precio=1350)

print(f"\n🔍 Verificando cambio de precio en la consulta:")
disponibles_actualizados = agencia.consultar_paquetes(destino="Cancún")
for p in disponibles_actualizados:
    print(f"    -> {p}")

print("\n-------------------------------------------------------------------\n")

print("--- 🧪 PRUEBA 2: Flujo de Reserva e Integridad (Evitar Eliminación) ---")
print(f"📅 Registrando reserva N°101 para Juan Pérez en el paquete de Roma...")
reserva1 = agencia.registrar_reserva(101, cliente1, paquete_roma, "2026-07-15", 2)

print(f"\n🔄 Confirmando la reserva N°101...")
agencia.confirmar_reserva(101)

print(f"\n⚠️ Intentando eliminar el paquete 'Roma' (P002) que tiene la reserva activa...")
agencia.eliminar_paquete("P002")

print(f"\n🔴 Cancelando la reserva N°101 para liberar el paquete...")
agencia.cancelar_reserva(101)

print(f"\n🗑️ Intentando eliminar el paquete 'Roma' (P002) nuevamente...")
agencia.eliminar_paquete("P002")

print("\n==================================================")
print("          TODAS LAS PRUEBAS FINALIZADAS           ")
print("==================================================")


# =================================================================
# 5. ENDPOINTS DE FLASK PARA POSTMAN
# =================================================================

@app.route('/paquetes', methods=['GET'])
def get_paquetes():
    destino = request.args.get('destino')
    p_min = request.args.get('precio_min', type=float, default=0)
    p_max = request.args.get('precio_max', type=float, default=float('inf'))
    
    filtrados = agencia.consultar_paquetes(destino, p_min, p_max)
    output = []
    for p in filtrados:
        output.append({
            "codigo": p.codigo,
            "nombre": p.nombre,
            "destino": p.destino,
            "duracion": p.duracion,
            "precio_base": p.precio_base,
            "descripcion": p.descripcion,
            "disponibilidad": p.disponibilidad
        })
    return jsonify(output)

@app.route('/reservas', methods=['POST'])
def post_reserva():
    data = request.get_json()
    
    # Buscamos el paquete solicitado por código
    paquete_encontrado = None
    for p in agencia.paquetes:
        if p.codigo == data.get('codigo_paquete'):
            paquete_encontrado = p
            break
            
    if not paquete_encontrado:
        return jsonify({"error": "Paquete turístico no encontrado"}), 404

    # Simulamos un cliente para la petición de Postman
    cliente_anonimo = Cliente("999", data.get('nombre_cliente', 'Pasajero Postman'), "correo@postman.com", "123", "Dirección")
    
    nueva_res = agencia.registrar_reserva(
        numero_reserva=data.get('numero_reserva'),
        cliente=cliente_anonimo,
        paquete=paquete_encontrado,
        fecha_reserva=data.get('fecha_reserva', '2026-01-01'),
        cantidad_personas=data.get('cantidad_personas', 1)
    )
    
    if nueva_res:
        return jsonify({
            "mensaje": "Reserva creada con éxito desde API",
            "numero_reserva": nueva_res.numero_reserva,
            "estado": nueva_res.estado
        }), 201
    else:
        return jsonify({"error": "El paquete no tiene disponibilidad"}), 400


# =================================================================
# 6. ENCENDIDO DEL SERVIDOR
# =================================================================
if __name__ == "__main__":
    print("\n==================================================")
    print("   SERVIDOR ACTIVO - ESCUCHANDO PETICIONES        ")
    print("   PROBAR EN POSTMAN CON: http://127.0.0.1:3000   ")
    print("==================================================")
    
    app.run(port=3000, debug=True)