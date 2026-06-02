from flask import Flask
from flask_mysqldb import MySQL
import os


mysql=MySQL()

def create_app():

    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    
    # Configuración de la base de datos
    app.config['MYSQL_HOST'] = os.getenv('MYSQLHOST')
    app.config['MYSQL_USER'] = os.getenv('MYSQLUSER')
    app.config['MYSQL_PASSWORD'] = os.getenv('MYSQLPASSWORD')
    app.config['MYSQL_DB'] = os.getenv('MYSQLDATABASE')
    app.config['SECRET_KEY'] = 'a3f8c2d1e4b7a9f0c3d2e1b4a7f8c2d1e4b7a9f0c3d2e1b4a7f8c2d1e4b7a9f0'
 


    from app.estudiante import estudiante
    from app.auth import auth
    from app.docente import docente
    from app.calificacion import calificacion
    from app.rector import rector

    app.register_blueprint(rector,
                           url_prefix='/rector'
                           )
    
    app.register_blueprint(docente, 
                           url_prefix='/docente'
                           )

    app.register_blueprint(auth,
                           url_prefix='/'
                           )
    
    app.register_blueprint(estudiante,
                           url_prefix='/estudiante'
                           )
    
    app.register_blueprint(calificacion,
                           url_prefix='/calificacion'
                           )

    


    mysql.init_app(app)
    return app

