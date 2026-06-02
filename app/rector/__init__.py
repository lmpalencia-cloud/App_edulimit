from flask import Blueprint

rector = Blueprint(
    'rector',
    __name__,
    template_folder='templates'
)

from . import routes