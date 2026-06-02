from flask import Blueprint

docente = Blueprint(
    'docente',
    __name__,
    template_folder='templates'
)

from . import routes