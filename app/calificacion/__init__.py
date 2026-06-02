from flask import Blueprint

calificacion = Blueprint('calificacion', __name__, template_folder='templates')
                
from . import routes