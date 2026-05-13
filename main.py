# ============================================================
# Universidad Nacional Abierta y a Distancia - UNAD
# Curso: Programación
# Fase 4 - Prácticas simuladas
# Estudiante que realiza: Angie Carolina Serna Montaño
#
# 
# Nota:
# Este archivo lo dejé en una sola parte para facilitar la revisión.
# La idea fue cumplir el manejo de clientes, servicios y reservas,
# sin usar base de datos y sin importar librerías externas.
# ============================================================


# ============================================================
# EXCEPCIONES PROPIAS DEL SISTEMA
# ============================================================

class ErrorAS(Exception):
    """Error general del sistema AS."""
    pass


class ClienteError(ErrorAS):
    """Error cuando un cliente tiene datos incorrectos."""
    pass


class ServicioError(ErrorAS):
    """Error cuando un servicio no cumple las validaciones."""
    pass


class ReservaError(ErrorAS):
    """Error cuando una reserva no se puede crear o procesar."""
    pass


class OperacionNoPermitidaError(ErrorAS):
    """Error cuando se intenta hacer una acción no permitida."""
    pass


# ============================================================
# FUNCIÓN SENCILLA PARA REGISTRAR EVENTOS
# ============================================================

def registrar_log(mensaje):
    """
    Registra eventos y errores en un archivo de texto.
    No se usa la librería logging para dejar el ejercicio más sencillo.
    """
    archivo = open("eventos_as.log", "a", encoding="utf-8")
    archivo.write(mensaje + "\n")
    archivo.close()


# ============================================================
# CLASE BASE
# ============================================================

class Entidad:
    """
    Clase base del sistema.
    Funciona como una clase general para clientes, servicios y reservas.
    """

    def __init__(self, codigo):
        if codigo is None or str(codigo).strip() == "":
            raise ValueError("El código no puede estar vacío.")

        self._codigo = str(codigo).strip()

    def obtener_codigo(self):
        return self._codigo

    def mostrar_info(self):
        # Este método se deja para que las clases hijas lo personalicen.
        raise NotImplementedError("La clase hija debe implementar mostrar_info().")


# ============================================================
# CLASE CLIENTE
# ============================================================

class Cliente(Entidad):
    """
    Representa un cliente de la empresa AS.
    Se usan atributos privados para aplicar encapsulación.
    """

    def __init__(self, codigo, nombre, identificacion, correo):
        super().__init__(codigo)

        if nombre is None or len(nombre.strip()) < 3:
            raise ClienteError("El nombre del cliente debe tener mínimo 3 caracteres.")

        if identificacion is None or not str(identificacion).isdigit():
            raise ClienteError("La identificación debe contener solo números.")

        if len(str(identificacion)) < 5:
            raise ClienteError("La identificación debe tener mínimo 5 números.")

        if correo is None or "@" not in correo or "." not in correo:
            raise ClienteError("El correo ingresado no es válido.")

        self.__nombre = nombre.strip()
        self.__identificacion = str(identificacion).strip()
        self.__correo = correo.strip()
        self.__activo = True

    def obtener_nombre(self):
        return self.__nombre

    def esta_activo(self):
        return self.__activo

    def mostrar_info(self):
        return "Cliente: " + self.__nombre + " | Documento: " + self.__identificacion + " | Correo: " + self.__correo


# ============================================================
# CLASE SERVICIO
# ============================================================

class Servicio(Entidad):
    """
    Clase general para los servicios.
    Aquí se simula una clase abstracta de forma sencilla.
    """

    def __init__(self, codigo, nombre, costo_base, disponible=True):
        super().__init__(codigo)

        if nombre is None or len(nombre.strip()) < 3:
            raise ServicioError("El nombre del servicio debe tener mínimo 3 caracteres.")

        if costo_base <= 0:
            raise ServicioError("El costo base debe ser mayor que cero.")

        self._nombre = nombre.strip()
        self._costo_base = float(costo_base)
        self._disponible = disponible

    def obtener_nombre(self):
        return self._nombre

    def esta_disponible(self):
        return self._disponible

    def validar_duracion(self, duracion):
        if duracion <= 0:
            raise ReservaError("La duración debe ser mayor que cero.")

    def aplicar_impuesto_y_descuento(self, valor, impuesto=0, descuento=0):
        """
        Este método permite calcular el costo con diferentes opciones.
        Sirve como una forma sencilla de manejar sobrecarga.
        """
        if valor <= 0:
            raise ServicioError("El valor calculado no puede ser menor o igual a cero.")

        if impuesto < 0 or impuesto > 1:
            raise ServicioError("El impuesto debe manejarse como decimal entre 0 y 1.")

        if descuento < 0 or descuento > 1:
            raise ServicioError("El descuento debe manejarse como decimal entre 0 y 1.")

        total = valor + (valor * impuesto)
        total = total - (total * descuento)

        return round(total, 2)

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        raise NotImplementedError("Cada servicio debe calcular su propio costo.")

    def descripcion(self):
        raise NotImplementedError("Cada servicio debe tener su propia descripción.")


# ============================================================
# SERVICIOS ESPECIALIZADOS
# ============================================================

class ReservaSala(Servicio):
    """Servicio para reservar una sala."""

    def __init__(self, codigo, nombre, costo_base, capacidad, tipo_sala, disponible=True):
        super().__init__(codigo, nombre, costo_base, disponible)

        if capacidad <= 0:
            raise ServicioError("La capacidad de la sala debe ser mayor que cero.")

        self.__capacidad = capacidad
        self.__tipo_sala = tipo_sala

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        self.validar_duracion(duracion)

        costo = self._costo_base * duracion

        # Si la sala es grande se cobra un pequeño recargo.
        if self.__capacidad > 20:
            costo = costo + (costo * 0.10)

        return self.aplicar_impuesto_y_descuento(costo, impuesto, descuento)

    def descripcion(self):
        return "Sala tipo " + self.__tipo_sala + " con capacidad para " + str(self.__capacidad) + " personas."

    def mostrar_info(self):
        return self._nombre + " | " + self.descripcion()


class AlquilerEquipo(Servicio):
    """Servicio para alquilar equipos."""

    def __init__(self, codigo, nombre, costo_base, tipo_equipo, cantidad, disponible=True):
        super().__init__(codigo, nombre, costo_base, disponible)

        if cantidad <= 0:
            raise ServicioError("La cantidad de equipos debe ser mayor que cero.")

        self.__tipo_equipo = tipo_equipo
        self.__cantidad = cantidad

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        self.validar_duracion(duracion)

        costo = self._costo_base * duracion * self.__cantidad

        return self.aplicar_impuesto_y_descuento(costo, impuesto, descuento)

    def descripcion(self):
        return "Alquiler de " + str(self.__cantidad) + " equipo(s): " + self.__tipo_equipo + "."

    def mostrar_info(self):
        return self._nombre + " | " + self.descripcion()


class AsesoriaEspecializada(Servicio):
    """Servicio para asesorías técnicas o profesionales."""

    def __init__(self, codigo, nombre, costo_base, tema, nivel, disponible=True):
        super().__init__(codigo, nombre, costo_base, disponible)

        nivel = nivel.lower()

        if nivel != "basico" and nivel != "medio" and nivel != "alto":
            raise ServicioError("El nivel debe ser basico, medio o alto.")

        self.__tema = tema
        self.__nivel = nivel

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        self.validar_duracion(duracion)

        multiplicador = 1

        if self.__nivel == "medio":
            multiplicador = 1.25

        if self.__nivel == "alto":
            multiplicador = 1.50

        costo = self._costo_base * duracion * multiplicador

        return self.aplicar_impuesto_y_descuento(costo, impuesto, descuento)

    def descripcion(self):
        return "Asesoría sobre " + self.__tema + " en nivel " + self.__nivel + "."

    def mostrar_info(self):
        return self._nombre + " | " + self.descripcion()


# ============================================================
# CLASE RESERVA
# ============================================================

class Reserva(Entidad):
    """
    Une cliente, servicio, duración y estado.
    También permite confirmar, cancelar y procesar una reserva.
    """

    def __init__(self, codigo, cliente, servicio, duracion):
        super().__init__(codigo)

        if not isinstance(cliente, Cliente):
            raise ReservaError("La reserva necesita un cliente válido.")

        if not isinstance(servicio, Servicio):
            raise ReservaError("La reserva necesita un servicio válido.")

        try:
            servicio.validar_duracion(duracion)
        except ReservaError as error:
            raise ReservaError("No fue posible crear la reserva por duración inválida.") from error

        self.__cliente = cliente
        self.__servicio = servicio
        self.__duracion = duracion
        self.__estado = "CREADA"
        self.__total = 0

        registrar_log("Reserva creada: " + self._codigo)

    def confirmar(self):
        if self.__estado != "CREADA":
            raise OperacionNoPermitidaError("Solo se confirman reservas en estado CREADA.")

        if not self.__servicio.esta_disponible():
            raise ServicioError("El servicio no está disponible actualmente.")

        self.__estado = "CONFIRMADA"
        registrar_log("Reserva confirmada: " + self._codigo)

    def cancelar(self):
        if self.__estado == "PROCESADA":
            raise OperacionNoPermitidaError("No se puede cancelar una reserva procesada.")

        if self.__estado == "CANCELADA":
            raise OperacionNoPermitidaError("La reserva ya estaba cancelada.")

        self.__estado = "CANCELADA"
        registrar_log("Reserva cancelada: " + self._codigo)

    def procesar(self, impuesto=0, descuento=0):
        if self.__estado != "CONFIRMADA":
            raise OperacionNoPermitidaError("Primero se debe confirmar la reserva.")

        try:
            self.__total = self.__servicio.calcular_costo(self.__duracion, impuesto, descuento)

        except ErrorAS as error:
            registrar_log("Error al procesar reserva " + self._codigo + ": " + str(error))
            raise ReservaError("No se pudo procesar la reserva.") from error

        else:
            self.__estado = "PROCESADA"
            registrar_log("Reserva procesada: " + self._codigo + " por valor " + str(self.__total))
            return self.__total

        finally:
            registrar_log("Finalizó intento de procesamiento para reserva: " + self._codigo)

    def mostrar_info(self):
        texto = "Reserva: " + self._codigo
        texto += " | Cliente: " + self.__cliente.obtener_nombre()
        texto += " | Servicio: " + self.__servicio.obtener_nombre()
        texto += " | Duración: " + str(self.__duracion) + " hora(s)"
        texto += " | Estado: " + self.__estado
        texto += " | Total: $" + str(self.__total)

        return texto


# ============================================================
# CLASE SISTEMA
# ============================================================

class SistemaAS:
    """
    Administra clientes, servicios y reservas en listas.
    No se usa base de datos.
    """

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, codigo, nombre, identificacion, correo):
        cliente = Cliente(codigo, nombre, identificacion, correo)
        self.clientes.append(cliente)
        registrar_log("Cliente registrado: " + codigo)
        return cliente

    def registrar_servicio(self, servicio):
        self.servicios.append(servicio)
        registrar_log("Servicio registrado: " + servicio.obtener_codigo())
        return servicio

    def crear_reserva(self, codigo, cliente, servicio, duracion):
        reserva = Reserva(codigo, cliente, servicio, duracion)
        self.reservas.append(reserva)
        return reserva

    def resumen(self):
        texto = "Clientes registrados: " + str(len(self.clientes))
        texto += " | Servicios registrados: " + str(len(self.servicios))
        texto += " | Reservas registradas: " + str(len(self.reservas))
        return texto


# ============================================================
# FUNCIÓN PARA PROBAR SIN QUE EL PROGRAMA SE DETENGA
# ============================================================

def probar_operacion(nombre, funcion):
    print("\n------------------------------------------------------------")
    print(nombre)
    print("------------------------------------------------------------")

    try:
        resultado = funcion()

    except ErrorAS as error:
        print("Error controlado:", error)
        registrar_log(nombre + " | Error controlado: " + str(error))

        if error.__cause__:
            print("Detalle técnico:", error.__cause__)
            registrar_log("Detalle técnico: " + str(error.__cause__))

    except Exception as error:
        print("Error no esperado:", error)
        registrar_log(nombre + " | Error no esperado: " + str(error))

    else:
        print("Operación realizada correctamente.")

        if resultado is not None:
            print(resultado)

    finally:
        print("Prueba terminada. El sistema sigue funcionando.")


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():
    sistema = SistemaAS()
    datos = {}

    print("============================================================")
    print("SISTEMA DE GESTIÓN DE CLIENTES, SERVICIOS Y RESERVAS")
    print("Empresa: AS")
    print("Curso: Programación")
    print("Estudiante que realiza: Angei Carolina Serna Montaño")
    print("Nota: versión sencilla para práctica simulada.")
    print("============================================================")

    probar_operacion(
        "1. Registrar cliente válido",
        lambda: datos.setdefault(
            "cliente1",
            sistema.registrar_cliente("C001", "Laura Gómez", "1020304050", "laura@email.com")
        ).mostrar_info()
    )

    probar_operacion(
        "2. Registrar cliente con nombre vacío",
        lambda: sistema.registrar_cliente("C002", "", "1234567", "prueba@email.com")
    )

    probar_operacion(
        "3. Registrar cliente con identificación incorrecta",
        lambda: sistema.registrar_cliente("C003", "Pedro Ruiz", "ABC123", "pedro@email.com")
    )

    probar_operacion(
        "4. Registrar sala válida",
        lambda: datos.setdefault(
            "sala",
            sistema.registrar_servicio(ReservaSala("S001", "Sala de Reuniones", 45000, 25, "empresarial"))
        ).mostrar_info()
    )

    probar_operacion(
        "5. Registrar sala con costo negativo",
        lambda: sistema.registrar_servicio(ReservaSala("S002", "Sala Mala", -30000, 10, "normal"))
    )

    probar_operacion(
        "6. Registrar alquiler de equipo con cantidad cero",
        lambda: sistema.registrar_servicio(AlquilerEquipo("S003", "Alquiler PC", 35000, "Portátil", 0))
    )

    probar_operacion(
        "7. Registrar servicio no disponible",
        lambda: datos.setdefault(
            "video_no_disponible",
            sistema.registrar_servicio(AlquilerEquipo("S004", "Video Beam", 30000, "Video Beam", 1, False))
        ).mostrar_info()
    )

    probar_operacion(
        "8. Registrar asesoría válida",
        lambda: datos.setdefault(
            "asesoria",
            sistema.registrar_servicio(AsesoriaEspecializada("S005", "Asesoría Python", 70000, "POO", "alto"))
        ).mostrar_info()
    )

    def reserva_correcta():
        reserva = sistema.crear_reserva("R001", datos["cliente1"], datos["sala"], 3)
        reserva.confirmar()
        reserva.procesar(0.19, 0.10)
        datos["reserva1"] = reserva
        return reserva.mostrar_info()

    probar_operacion(
        "9. Crear, confirmar y procesar reserva válida",
        reserva_correcta
    )

    probar_operacion(
        "10. Crear reserva con duración negativa",
        lambda: sistema.crear_reserva("R002", datos["cliente1"], datos["sala"], -2)
    )

    def reserva_servicio_no_disponible():
        reserva = sistema.crear_reserva("R003", datos["cliente1"], datos["video_no_disponible"], 2)
        reserva.confirmar()
        return reserva.mostrar_info()

    probar_operacion(
        "11. Confirmar reserva con servicio no disponible",
        reserva_servicio_no_disponible
    )

    def procesar_sin_confirmar():
        reserva = sistema.crear_reserva("R004", datos["cliente1"], datos["asesoria"], 1)
        reserva.procesar(0.19, 0)
        return reserva.mostrar_info()

    probar_operacion(
        "12. Procesar una reserva sin confirmar",
        procesar_sin_confirmar
    )

    def cancelar_reserva():
        reserva = sistema.crear_reserva("R005", datos["cliente1"], datos["asesoria"], 2)
        reserva.confirmar()
        reserva.cancelar()
        return reserva.mostrar_info()

    probar_operacion(
        "13. Confirmar y cancelar reserva",
        cancelar_reserva
    )

    print("\n============================================================")
    print("RESUMEN FINAL")
    print("============================================================")
    print(sistema.resumen())
    print("Se generó el archivo de eventos: eventos_as.log")


main()5
