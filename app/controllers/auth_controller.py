from flask import jsonify, request

from app.database.connection import db
from app.middlewares.auth_middleware import rol_requerido
from app.models.usuario import Usuario
from app.services.auth_service import (asignar_paciente, iniciar_sesion,
                                       registrar_usuario)


def registrar_controller():
    data = request.get_json() or {}
    nombre = data.get("nombre")
    correo = data.get("correo")
    contrasena = data.get("contrasena")
    rol = data.get("rol")
    if not nombre:
        return jsonify({"error": "El campo nombre es obligatorio"}), 400
    if not correo:
        return jsonify({"error": "El campo correo es obligatorio"}), 400
    if not contrasena:
        return jsonify({"error": "El campo contraseña es obligatorio"}), 400
    if not rol:
        return jsonify({"error": "El campo rol es obligatorio"}), 400

    resultado = registrar_usuario(nombre, correo, contrasena, rol)
    if resultado is None:
        return (
            jsonify({"error": "Este correo ya esta regstrado intenten con otro"}),
            400,
        )

    return (
        jsonify(
            {
                "mensaje": "Usuario registrado exitosamente",
                "usuario": resultado.to_dict(),
            }
        ),
        201,
    )


def iniciar_sesion_controller():
    data = request.get_json() or {}
    correo = data.get("correo")
    contrasena = data.get("contrasena")
    if not correo:
        return jsonify({"error": "El campo correo es obligatorio"}), 400
    if not contrasena:
        return jsonify({"error": "El campo contraseña es obligatorio"}), 400
    resultado = iniciar_sesion(correo, contrasena)
    if resultado is None:
        return (
            jsonify({"error": "credenciales incorrectas ingrese bien sus datos"}),
            401,
        )
    return jsonify(resultado), 200


@rol_requerido("cuidador", "admin")
def asignar_paciente_controller():
    data = request.get_json() or {}
    cuidador_id = data.get("cuidador_id")
    paciente_id = data.get("paciente_id")

    if cuidador_id is None:
        return jsonify({"error": "El campo cuidador_id es obligatorio"}), 400
    if paciente_id is None:
        return jsonify({"error": "El campo paciente_id es obligatorio"}), 400

    try:
        cuidador_id_num = int(cuidador_id)
        paciente_id_num = int(paciente_id)
    except (ValueError, TypeError):
        return (
            jsonify(
                {"error": "Los campos cuidador_id y paciente_id deben ser numéricos"}
            ),
            400,
        )

    if cuidador_id_num == paciente_id_num:
        return (
            jsonify(
                {"error": "Un cuidador no puede asignarse a sí mismo como paciente"}
            ),
            400,
        )

    paciente = db.session.get(Usuario, paciente_id_num)
    rol_usuario = (getattr(paciente, "rol", "") or "").strip().lower()
    if not paciente or rol_usuario != "paciente":
        return (
            jsonify(
                {
                    "error": "El paciente_id indicado no corresponde a un usuario con rol paciente"
                }
            ),
            400,
        )

    resultado = asignar_paciente(cuidador_id_num, paciente_id_num)

    if resultado is None:
        return jsonify({"error": "Esta asignación ya existe"}), 400

    return (
        jsonify(
            {
                "mensaje": "Paciente asignado al cuidador exitosamente",
                "asignacion": resultado.to_dict(),
            }
        ),
        201,
    )


@rol_requerido("admin")
def listar_usuarios_controller():
    usuarios = Usuario.query.all()
    return jsonify([u.to_dict() for u in usuarios]), 200


@rol_requerido("admin")
def cambiar_rol_controller(usuario_id):
    data = request.get_json() or {}
    nuevo_rol = data.get("rol")
    usuario = db.session.get(Usuario, usuario_id)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404

    usuario.rol = nuevo_rol
    db.session.commit()
    return jsonify({"mensaje": "Rol actualizado", "usuario": usuario.to_dict()}), 200


@rol_requerido("admin")
def eliminar_usuario_controller(usuario_id):
    usuario = db.session.get(Usuario, usuario_id)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404

    db.session.delete(usuario)
    db.session.commit()
    return jsonify({"mensaje": "Usuario eliminado"}), 200
