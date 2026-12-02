from flask_jwt_extended import create_access_token

from app.database.connection import bcrypt, db
from app.models.paciente_cuidador import PacienteCuidador
from app.models.usuario import Usuario


def registrar_usuario(nombre, correo, contrasena, rol):
    usuario_existe = Usuario.query.filter_by(correo=correo).first()
    if usuario_existe:
        return None

    contrasena_hash = bcrypt.generate_password_hash(contrasena)

    nuevo_usuario = Usuario(
        nombre=nombre, correo=correo, contrasena_hash=contrasena_hash, rol=rol
    )
    db.session.add(nuevo_usuario)
    db.session.commit()
    return nuevo_usuario


def iniciar_sesion(correo, contrasena):
    usuario_existe = Usuario.query.filter_by(correo=correo).first()
    if not usuario_existe:
        return None

    verificar_contrasena = bcrypt.check_password_hash(
        usuario_existe.contrasena_hash, contrasena
    )
    if verificar_contrasena is False:
        return None

    # Buscamos si el usuario es cuidador y tiene un paciente asignado
    paciente_asignado_id = None
    if usuario_existe.rol == "cuidador":
        # Buscamos en la tabla intermedia
        asignacion = PacienteCuidador.query.filter_by(
            cuidador_id=usuario_existe.id
        ).first()
        if asignacion:
            paciente_asignado_id = asignacion.paciente_id

    # Preparamos los datos que van a viajar al frontend
    datos_usuario = {
        "id": usuario_existe.id,
        "nombre": usuario_existe.nombre,
        "rol": usuario_existe.rol,
        "pacienteAsignadoId": paciente_asignado_id,
    }

    token = create_access_token(
        identity=str(usuario_existe.id), additional_claims={"rol": usuario_existe.rol}
    )
    return {
        "token": token,
        "usuario": datos_usuario,
        "id": usuario_existe.id,
        "nombre": usuario_existe.nombre,
        "rol": usuario_existe.rol,
    }


def asignar_paciente(cuidador_id, paciente_id):
    paciente_cuidador_existe = PacienteCuidador.query.filter_by(
        cuidador_id=cuidador_id, paciente_id=paciente_id
    ).first()
    if paciente_cuidador_existe:
        return None

    nuevo_paciente_cuidador = PacienteCuidador(
        cuidador_id=cuidador_id, paciente_id=paciente_id
    )

    db.session.add(nuevo_paciente_cuidador)
    db.session.commit()
    return nuevo_paciente_cuidador
