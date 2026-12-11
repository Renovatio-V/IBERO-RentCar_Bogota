from ..modelos import Usuario
from ..repositorios import UsuarioRepositorio
from .excepciones import AutenticacionError


class AutenticacionServicio:
    def __init__(self, usuarios: UsuarioRepositorio):
        self.usuarios = usuarios

    def autenticar(self, email: str, contrasena: str) -> Usuario:
        usuario = self.usuarios.obtener_por_email(email or "")
        if not usuario or not usuario.verificar_contrasena(contrasena or ""):
            raise AutenticacionError("Correo o contraseña incorrectos.")
        return usuario
