from flask import Blueprint

estudiante = Blueprint(
    'estudiante',
    __name__,
    template_folder='templates'
)

from . import routes