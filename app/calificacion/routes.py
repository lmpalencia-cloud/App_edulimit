from flask import flash, render_template
from flask import request, redirect, url_for
from flask import session
from app import mysql
from . import calificacion

@calificacion.route('/registrar_calificacion', methods=['POST'])
def registrar_calificacion():
    id_usuario = session['id_usuario']
    id_tarea = request.form['id_tarea']
    nota = request.form['nota']

    cursor = mysql.connection.cursor()

    try:
        cursor.execute('''
            INSERT INTO calificacion (id_usuario, id_tarea, nota)
            VALUES (%s, %s, %s)
            ''', (id_usuario, id_tarea, nota))
        mysql.connection.commit()
    
        flash('Calificación registrada exitosamente')
        return redirect(url_for('docente.dashboard'))
 
    except Exception as e:
        mysql.connection.rollback()
        flash(str(e))
        return redirect(url_for('docente.dashboard'))
    finally:
        cursor.close()
