"""
Servicio de conexion al dispositivo ZKTeco MB360.
Encapsula todas las operaciones contra el reloj usando la libreria pyzk.
Mantiene una unica instancia de conexion (singleton) para evitar conflictos.
"""
from zk import ZK
from datetime import datetime


class ZkService:
    """Gestiona la conexion y operaciones con el dispositivo ZKTeco."""

    def __init__(self):
        # Instancia de conexion activa (None = desconectado)
        self._conn = None
        # Instancia ZK configurada
        self._zk = None

    @property
    def conectado(self):
        """Indica si hay una conexion activa al dispositivo."""
        return self._conn is not None

    def conectar(self, ip, port=4370, timeout=5, password=0):
        """
        Establece conexion TCP con el dispositivo ZKTeco.
        Retorna informacion basica del dispositivo si la conexion es exitosa.
        """
        if self._conn:
            raise ConnectionError("Ya existe una conexion activa. Desconecte primero.")

        self._zk = ZK(ip, port=port, timeout=timeout, password=password)
        self._conn = self._zk.connect()
        self._conn.disable_device()

        # Obtener info basica del dispositivo
        info = {
            "firmware": self._conn.get_firmware_version(),
            "serial": self._conn.get_serialnumber(),
            "nombre": self._conn.get_device_name(),
            "mac": self._conn.get_mac(),
            "plataforma": self._conn.get_platform(),
        }

        self._conn.enable_device()
        return info

    def desconectar(self):
        """Cierra la conexion con el dispositivo."""
        if not self._conn:
            raise ConnectionError("No hay conexion activa.")

        self._conn.disconnect()
        self._conn = None
        self._zk = None

    def obtener_info(self):
        """Obtiene informacion detallada del dispositivo conectado."""
        self._verificar_conexion()
        self._conn.disable_device()

        info = {
            "firmware": self._conn.get_firmware_version(),
            "serial": self._conn.get_serialnumber(),
            "nombre": self._conn.get_device_name(),
            "mac": self._conn.get_mac(),
            "plataforma": self._conn.get_platform(),
            "usuarios_registrados": len(self._conn.get_users()),
            "registros_asistencia": len(self._conn.get_attendance()),
        }

        self._conn.enable_device()
        return info

    def reiniciar_dispositivo(self):
        """Reinicia el dispositivo. La conexion se pierde despues de esto."""
        self._verificar_conexion()
        self._conn.restart()
        self._conn = None
        self._zk = None

    # --- Usuarios ---

    def listar_usuarios(self):
        """
        Obtiene todos los usuarios registrados en el dispositivo.
        Retorna una lista de diccionarios con los datos de cada usuario.
        """
        self._verificar_conexion()
        self._conn.disable_device()
        usuarios = self._conn.get_users()
        self._conn.enable_device()

        return [
            {
                "uid": u.uid,
                "user_id": u.user_id,
                "nombre": u.name,
                "privilegio": u.privilege,
                "grupo": u.group_id,
            }
            for u in usuarios
        ]

    def crear_usuario(self, uid, nombre, privilegio=0, password="", grupo_id="", user_id=""):
        """
        Crea un nuevo usuario en el dispositivo.
        - uid: identificador unico numerico
        - nombre: nombre del empleado
        - privilegio: 0=usuario, 14=admin
        - password: contrasena (opcional)
        - user_id: ID alfanumerico (opcional)
        """
        self._verificar_conexion()
        self._conn.disable_device()
        self._conn.set_user(
            uid=uid,
            name=nombre,
            privilege=privilegio,
            password=password,
            group_id=grupo_id,
            user_id=user_id,
        )
        self._conn.enable_device()

    def eliminar_usuario(self, uid):
        """Elimina un usuario del dispositivo por su UID."""
        self._verificar_conexion()
        self._conn.disable_device()
        self._conn.delete_user(uid=uid)
        self._conn.enable_device()

    # --- Asistencia ---

    def obtener_asistencia(self):
        """
        Obtiene todos los registros de asistencia del dispositivo.
        Retorna lista de fichadas con user_id, timestamp y estado.
        """
        self._verificar_conexion()
        self._conn.disable_device()
        registros = self._conn.get_attendance()
        self._conn.enable_device()

        return [
            {
                "user_id": r.user_id,
                "timestamp": r.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "fecha": r.timestamp.strftime("%Y-%m-%d"),
                "hora": r.timestamp.strftime("%H:%M:%S"),
                "estado": r.status,
                "tipo": r.punch,
            }
            for r in registros
        ]

    def limpiar_asistencia(self):
        """
        Elimina TODOS los registros de asistencia del dispositivo.
        ATENCION: Esta operacion es irreversible.
        """
        self._verificar_conexion()
        self._conn.disable_device()
        self._conn.clear_attendance()
        self._conn.enable_device()

    # --- Huellas ---

    def obtener_huella(self, uid, temp_id=0):
        """
        Obtiene el template de huella digital de un usuario.
        - uid: UID del usuario
        - temp_id: indice del dedo (0-9)
        Retorna los datos del template en formato base64-like.
        """
        self._verificar_conexion()
        self._conn.disable_device()
        template = self._conn.get_user_template(uid=uid, temp_id=temp_id)
        self._conn.enable_device()

        if template is None:
            return None

        return {
            "uid": uid,
            "temp_id": temp_id,
            "size": template.size,
            "valid": template.valid,
        }

    def eliminar_huella(self, uid, temp_id=0):
        """Elimina el template de huella de un usuario."""
        self._verificar_conexion()
        self._conn.disable_device()
        self._conn.delete_user_template(uid=uid, temp_id=temp_id)
        self._conn.enable_device()

    # --- Captura en vivo ---

    def iniciar_captura_viva(self, callback):
        """
        Activa el modo de captura en tiempo real.
        Llama al callback con cada evento de fichada detectado.
        NOTA: Este metodo es bloqueante; debe ejecutarse en un thread separado.
        """
        self._verificar_conexion()
        for fichada in self._conn.live_capture():
            if fichada is not None:
                evento = {
                    "user_id": fichada.user_id,
                    "timestamp": fichada.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    "estado": fichada.status,
                    "tipo": fichada.punch,
                }
                callback(evento)

    # --- Metodos internos ---

    def _verificar_conexion(self):
        """Lanza error si no hay conexion activa."""
        if not self._conn:
            raise ConnectionError("No hay conexion activa al dispositivo.")


# Instancia singleton del servicio
zk_service = ZkService()
