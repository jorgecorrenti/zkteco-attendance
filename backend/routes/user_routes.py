"""
Rutas REST para gestion de usuarios del dispositivo ZKTeco.
Permite listar, crear y eliminar usuarios registrados en el reloj.
"""
from flask import Blueprint, jsonify, request
from services.zk_service import zk_service

# Blueprint con prefijo /api/users
user_bp = Blueprint("user", __name__, url_prefix="/api/users")


@user_bp.route("/", methods=["GET"])
def listar():
    """
    GET /api/users/
    Retorna la lista completa de usuarios registrados en el dispositivo.
    Cada usuario incluye: uid, user_id, nombre, privilegio, grupo.
    """
    try:
        usuarios = zk_service.listar_usuarios()
        return jsonify({"ok": True, "usuarios": usuarios, "total": len(usuarios)})
    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@user_bp.route("/", methods=["POST"])
def crear():
    """
    POST /api/users/
    Crea un nuevo usuario en el dispositivo.
    Body JSON requerido:
    {
        "uid": 1,              (requerido) identificador unico numerico
        "nombre": "Juan Perez" (requerido) nombre del empleado
        "privilegio": 0,       (opcional) 0=usuario, 14=admin
        "password": "",        (opcional) contrasena
        "user_id": "EMP001"    (opcional) ID alfanumerico
    }
    """
    try:
        data = request.get_json()
        if not data or "uid" not in data or "nombre" not in data:
            return jsonify({"ok": False, "mensaje": "Se requieren los campos 'uid' y 'nombre'"}), 400

        zk_service.crear_usuario(
            uid=int(data["uid"]),
            nombre=data["nombre"],
            privilegio=int(data.get("privilegio", 0)),
            password=str(data.get("password", "")),
            user_id=str(data.get("user_id", "")),
        )
        return jsonify({"ok": True, "mensaje": f"Usuario '{data['nombre']}' creado correctamente"})

    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500


@user_bp.route("/<int:uid>", methods=["DELETE"])
def eliminar(uid):
    """
    DELETE /api/users/<uid>
    Elimina un usuario del dispositivo por su UID numerico.
    """
    try:
        zk_service.eliminar_usuario(uid)
        return jsonify({"ok": True, "mensaje": f"Usuario UID {uid} eliminado"})
    except ConnectionError as e:
        return jsonify({"ok": False, "mensaje": str(e)}), 409
    except Exception as e:
        return jsonify({"ok": False, "mensaje": f"Error: {str(e)}"}), 500
