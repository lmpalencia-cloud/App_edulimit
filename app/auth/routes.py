from . import auth
from flask import flash, render_template
from flask import request, redirect, url_for
from flask import session
from app import mysql

@auth.route('/')
def index():
    session.clear()  # Limpiar la sesión al acceder a la página de inicio
    return render_template('auth/login.html')

@auth.route('/register_estudiante', methods=['GET'])
def register_estudiante():
    return render_template('estudiante/register.html')

@auth.route('/register_docente', methods=['GET'])
def register_docente():
    return render_template('docente/register.html')

@auth.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    cursor = mysql.connection.cursor()
    cursor.execute('SELECT * FROM usuario WHERE email = %s AND password = %s',
                   (email, password))
    user = cursor.fetchone()
    cursor.close()
    if user:
        session['id_usuario'] = user[0]
        session['nombre'] = user[1]
        session['rol'] = user[5]  # el rol está en la columna 6
        if user[5] == 'rector':
            return redirect(url_for('rector.dashboard'))
        elif user[5] == 'estudiante':
            return redirect(url_for('estudiante.dashboard'))
        elif user[5] == 'docente':
            return redirect(url_for('docente.dashboard'))       
    else:
        flash('Correo electrónico o contraseña incorrectos')
        return redirect(url_for('auth.index'))
