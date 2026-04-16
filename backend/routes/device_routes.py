"""
Rutas REST para operaciones del dispositivo ZKTeco.
Incluye: conectar, desconectar, info del dispositivo, reiniciar.
"""
from flask import Blueprint, jsonify, request, current_app
from services.zk_service import zk_service

# Blueprint con prefijo /api/device
device_bp = Blueprint("device", __name__, url_prefix="/api/device")


@device_bp.route("/connect", methods=["POST"])
def conectar():
    """
    POST /api/device/connect
    Conecta al dispositivo ZKTeco usando la IP/puerto del .env
    o los valores enviados en el body JSON.
    Body opcional: { "ip": "192.168.1.201", "port": 4370 }
    """
    try:
        data = request.get_json(silent=True) or {}
        ip = data.get("ip", current_app.config["DEVICE_IP"])
        port = data.get("port", current_app.config["DEVICE_PORT"])
        password = data.get("password", current_app.config["DEVICE_PASSWORD"])
        timeout = data.get("timeout", current_app.config["DEVICE_TIMEOUT"])

        info = zk_service.conectar(ip, port=port, timeout=timeout, password=password)
        return jsonify({"ok": True, "mensaje": "Conectado al dispositivo", "info": info})

    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error de conexion: {str(e)}"}), 500


@device_bp.route("/disconnect", methods=["POST"])
def desconectar():
    """
    POST /api/device/disconnect
    Cierra la conexion activa con el dispositivo.
    """
    try:
        zk_service.desconectar()
        return jsonify({"ok": True, "mensaje": "Desconectado del dispositivo"})
    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@device_bp.route("/info", methods=["GET"])
def info():
    """
    GET /api/device/info
    Retorna informacion detallada del dispositivo conectado:
    firmware, serial, nombre, MAC, plataforma, cantidad de usuarios y registros.
    """
    try:
        info = zk_service.obtener_info()
        return jsonify({"ok": True, "info": info})
    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@device_bp.route("/status", methods=["GET"])
def status():
    """
    GET /api/device/status
    Retorna si el dispositivo esta conectado o no.
    No requiere conexion activa.
    """
    return jsonify({"ok": True, "conectado": zk_service.conectado})


@device_bp.route("/restart", methods=["POST"])
def reiniciar():
    """
    POST /api/device/restart
    Reinicia el dispositivo. La conexion se pierde despues de esto.
    """
    try:
        zk_service.reiniciar_dispositivo()
        return jsonify({"ok": True, "mensaje": "Dispositivo reiniciado. Conexion cerrada."})
    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500
