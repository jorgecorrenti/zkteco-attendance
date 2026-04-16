"""
Rutas REST para registros de asistencia del dispositivo ZKTeco.
Permite consultar fichadas, filtrar por fecha y limpiar registros.
"""
from flask import Blueprint, jsonify, request
from services.zk_service import zk_service

# Blueprint con prefijo /api/attendance
attendance_bp = Blueprint("attendance", __name__, url_prefix="/api/attendance")


@attendance_bp.route("/", methods=["GET"])
def listar():
    """
    GET /api/attendance/
    Retorna todos los registros de asistencia del dispositivo.
    Query params opcionales:
        - fecha: filtra por fecha (formato YYYY-MM-DD)
        - user_id: filtra por ID de usuario
    Cada registro incluye: user_id, timestamp, fecha, hora, estado, tipo.
    """
    try:
        registros = zk_service.obtener_asistencia()

        # Filtro opcional por fecha
        fecha = request.args.get("fecha")
        if fecha:
            registros = [r for r in registros if r["fecha"] == fecha]

        # Filtro opcional por user_id
        user_id = request.args.get("user_id")
        if user_id:
            registros = [r for r in registros if str(r["user_id"]) == str(user_id)]

        return jsonify({"ok": True, "registros": registros, "total": len(registros)})

    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@attendance_bp.route("/clear", methods=["DELETE"])
def limpiar():
    """
    DELETE /api/attendance/clear
    Elimina TODOS los registros de asistencia del dispositivo.
    Requiere confirmacion via query param: ?confirmar=si
    ATENCION: Esta operacion es irreversible.
    """
    try:
        confirmacion = request.args.get("confirmar", "")
        if confirmacion.lower() != "si":
            return jsonify({
                "ok": False,
                "mensaje": "Debe confirmar la operacion con ?confirmar=si"
            }), 400

        zk_service.limpiar_asistencia()
        return jsonify({"ok": True, "mensaje": "Registros de asistencia eliminados"})

    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@attendance_bp.route("/fingerprint/<int:uid>", methods=["GET"])
def obtener_huella(uid):
    """
    GET /api/attendance/fingerprint/<uid>?temp_id=0
    Obtiene info del template de huella digital de un usuario.
    - uid: UID del usuario
    - temp_id: indice del dedo (0-9), default 0
    """
    try:
        temp_id = int(request.args.get("temp_id", 0))
        template = zk_service.obtener_huella(uid, temp_id)

        if template is None:
            return jsonify({"ok": False, "mensaje": f"No se encontro huella para UID {uid}, dedo {temp_id}"}), 404

        return jsonify({"ok": True, "huella": template})

    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@attendance_bp.route("/fingerprint/<int:uid>", methods=["DELETE"])
def eliminar_huella(uid):
    """
    DELETE /api/attendance/fingerprint/<uid>?temp_id=0
    Elimina el template de huella de un usuario.
    """
    try:
        temp_id = int(request.args.get("temp_id", 0))
        zk_service.eliminar_huella(uid, temp_id)
        return jsonify({"ok": True, "mensaje": f"Huella eliminada para UID {uid}, dedo {temp_id}"})

    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500
