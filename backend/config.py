"""
Configuracion de la aplicacion.
Lee variables de entorno desde .env o variables del sistema.
"""
import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-secreta-desarrollo")
    DEVICE_IP = os.getenv("DEVICE_IP", "192.168.1.201")
    DEVICE_PORT = int(os.getenv("DEVICE_PORT", 4370))
    DEVICE_PASSWORD = int(os.getenv("DEVICE_PASSWORD", 0))
    DEVICE_TIMEOUT = int(os.getenv("DEVICE_TIMEOUT", 5))
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
