"""
Aplicacion principal Flask para el servicio ZKTeco Attendance.
Registra los blueprints de rutas y configura CORS para el frontend.
"""
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from config import Config
from routes.device_routes import device_bp
from routes.user_routes import user_bp
from routes.attendance_routes import attendance_bp

# Cargar variables de entorno desde .env
load_dotenv()


def create_app():
    """Factory de la aplicacion Flask."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Habilitar CORS para permitir llamadas desde el frontend
    CORS(app)

    # Registrar blueprints (cada grupo de rutas)
    app.register_blueprint(device_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(attendance_bp)

    # Ruta de health check
    @app.route("/api/health", methods=["GET"])
    def health():
        """GET /api/health - Verifica que el backend este funcionando."""
        return {"ok": True, "servicio": "zkteco-attendance-api"}

    return app


# Punto de entrada para desarrollo local
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
