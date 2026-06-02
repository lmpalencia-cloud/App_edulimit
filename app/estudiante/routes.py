from . import estudiante
from flask import flash, render_template, session   
from flask import request, redirect, url_for

from app import mysql

@estudiante.route('/dashboard')
def dashboard():
    id_usuario = session['id_usuario']
    cursor = mysql.connection.cursor()
    cursor.execute('''SELECT e.id_usuario AS id_estudiante,
                    d.id_usuario AS id_docente,
                    CONCAT(u.nombre, ' ', u.apellido) AS docente,
                    m.nombre_materia, 
                   c.grado
                   
                    FROM estudiante e
                    JOIN curso c ON e.id_curso = c.id_curso
                    JOIN materia m ON c.id_curso = m.id_curso
                    JOIN docente d ON m.id_usuario = d.id_usuario
                    JOIN usuario u ON d.id_usuario = u.id_usuario
                    WHERE e.id_usuario = %s''', (id_usuario,))
    materias = cursor.fetchall()


    cursor.execute('''SELECT r.titulo, r.url_acceso, m.nombre_materia,
                    CONCAT(u.nombre, ' ', u.apellido) AS docente, r.tipo_archivo
                    FROM estudiante e
                    JOIN curso c ON e.id_curso = c.id_curso
                    JOIN materia m ON c.id_curso = m.id_curso
                    JOIN materia_recurso mr ON m.id_materia = mr.id_materia
                    JOIN recurso_educativo r ON mr.id_recurso = r.id_recurso
                    JOIN docente d ON m.id_usuario = d.id_usuario
                   JOIN usuario u ON d.id_usuario = u.id_usuario
                    WHERE e.id_usuario = %s
                    ORDER BY m.nombre_materia, r.titulo
                    ''', (id_usuario,))

    materiales = cursor.fetchall()

    cursor.execute('''SELECT t.id_tarea, t.titulo, m.nombre_materia, t.fecha_entrega,
                    CONCAT(u.nombre, ' ', u.apellido) AS docente
                    FROM estudiante e
                    JOIN curso c
                    ON e.id_curso = c.id_curso
                    JOIN materia m
                    ON c.id_curso = m.id_curso
                    JOIN tarea t
                    ON m.id_materia = t.id_materia
                    JOIN docente d
                    ON m.id_usuario = d.id_usuario
                    JOIN usuario u
                    ON d.id_usuario = u.id_usuario
                    WHERE e.id_usuario = %s
                    ORDER BY t.fecha_entrega
                ''', (id_usuario,))
    
    actividades = cursor.fetchall()
    cursor.execute('''SELECT m.nombre_materia,
                    CONCAT(u.nombre, ' ', u.apellido) AS docente,
                    ROUND(AVG(c.nota), 2) AS promedio_calificaciones
                    FROM calificacion c
                    JOIN tarea t ON c.id_tarea = t.id_tarea
                    JOIN materia m ON t.id_materia = m.id_materia
                    JOIN docente d ON m.id_usuario = d.id_usuario
                    JOIN usuario u ON d.id_usuario = u.id_usuario
                    WHERE c.id_usuario = %s
                    GROUP BY m.id_materia, m.nombre_materia, d.id_usuario, u.nombre, u.apellido
                   ORDER BY m.nombre_materia
                    ''', (id_usuario,))

    calificaciones = cursor.fetchall()

    return render_template('estudiante/dashboard.html', materias=materias, actividades=actividades, materiales=materiales, calificaciones=calificaciones)

@estudiante.route('/ingresar')
def ingresar_estudiante():
    return render_template('estudiante/register.html')

@estudiante.route('/guardar', methods=['POST'])
def guardar_estudiante():

    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    password = request.form['password']

    rol = 'estudiante'

    cursor = mysql.connection.cursor()

    try:

        # Verificar email existente
        cursor.execute(
            'SELECT id_usuario FROM usuario WHERE email = %s',
            (email,)
        )

        if cursor.fetchone():
            flash('Este correo ya está registrado')
            return redirect(url_for('estudiante.ingresar_estudiante'))

        # Insertar usuario
        cursor.execute('''
            INSERT INTO usuario
            (nombre, apellido, email, password, rol)
            VALUES (%s, %s, %s, %s, %s)
        ''', (nombre, apellido, email, password, rol))

        id_usuario = cursor.lastrowid

        cursor.execute('''
            INSERT INTO estudiante
            (id_usuario, id_curso)
            VALUES (%s, NULL)
        ''', (id_usuario,))

        mysql.connection.commit()

        flash('Registro exitoso, inicie sesión')

    except Exception as e:

        mysql.connection.rollback()
        flash(f'Error: {str(e)}')

    finally:
        cursor.close()

    return redirect(url_for('estudiante.ingresar_estudiante'))



@estudiante.route('/eliminar_cuenta', methods=['POST'])
def eliminar_cuenta():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        # Eliminar primero de estudiante (FK), luego de usuario
        cursor.execute('DELETE FROM estudiante WHERE id_usuario = %s', (id_usuario,))
        cursor.execute('DELETE FROM usuario WHERE id_usuario = %s', (id_usuario,))
        mysql.connection.commit()
        session.clear()
        flash('Cuenta eliminada exitosamente')
        return redirect(url_for('auth.index'))
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo eliminar la cuenta: ' + str(e))
        return redirect(url_for('estudiante.perfil'))
    finally:
        if cursor:
            cursor.close()

#STORED PROCEDURE

@estudiante.route('/matricular', methods=['POST'])
def matricular_estudiante():
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    password = request.form['password']
    id_curso = request.form['id_curso']

    cursor = mysql.connection.cursor()
    try:
        cursor.callproc('sp_matricular_estudiante', 
                        (nombre, apellido, email, password, id_curso))
        mysql.connection.commit()
        flash('Estudiante matriculado exitosamente')
        return redirect(url_for('auth.index'))

    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo matricular al estudiante: ' + str(e))
        return redirect(url_for('estudiante.matricular_estudiante'))

    finally:
        cursor.close()

@estudiante.route('/get_alertas')
def get_alertas():
    """Obtiene las materias con baja nota para mostrar alertas"""
    from flask import jsonify
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT m.nombre_materia, ROUND(AVG(cal.nota), 2) as promedio
            FROM calificacion cal
            JOIN tarea t ON cal.id_tarea = t.id_tarea
            JOIN materia m ON t.id_materia = m.id_materia
            WHERE cal.id_usuario = %s
            GROUP BY m.id_materia, m.nombre_materia
            HAVING AVG(cal.nota) < 3.0
            ORDER BY promedio ASC
        ''', (id_usuario,))
        alertas = cursor.fetchall()
        alertas_list = [{'materia': a[0], 'promedio': float(a[1])} for a in alertas]
        return jsonify({'alertas': alertas_list, 'total': len(alertas_list)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor:
            cursor.close()

@estudiante.route('/perfil')
def perfil():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT u.nombre, u.apellido, u.email, u.password
            FROM usuario u
            JOIN estudiante e ON u.id_usuario = e.id_usuario
            WHERE u.id_usuario = %s
        ''', (id_usuario,))
        datos = cursor.fetchone()
        return render_template('estudiante/perfil.html', datos=datos)
    except Exception as e:
        flash('ERROR: No se pudo cargar el perfil: ' + str(e))
        return redirect(url_for('estudiante.dashboard'))
    finally:
        if cursor:
            cursor.close()

@estudiante.route('/actualizar_perfil', methods=['POST'])
def actualizar_perfil():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        nombre = request.form.get('nombre', '').strip()
        apellido = request.form.get('apellido', '').strip()
        email = request.form.get('email', '').strip()
        password_actual = request.form.get('password_actual', '').strip()
        password_nueva = request.form.get('password_nueva', '').strip()
        
        
        if not nombre or not apellido or not email or not password_actual   :
            flash('ERROR: Todos los campos son requeridos')
            return redirect(url_for('estudiante.perfil'))
        
        cursor = mysql.connection.cursor()
        
        #verificar contaseña actual
        cursor.execute('SELECT password FROM usuario WHERE id_usuario = %s', (id_usuario,))
        current_password = cursor.fetchone()

        if not current_password or current_password[0] != password_actual:
            flash('ERROR: Contraseña actual incorrecta')
            return redirect(url_for('estudiante.perfil'))
        
         # Si hay nueva contraseña usarla, si no mantener la actual
        password_final = password_nueva if password_nueva else password_actual
       
        # Actualizar usuario
        cursor.execute('''
            UPDATE usuario
            SET nombre = %s, apellido = %s, email = %s, password = %s
            WHERE id_usuario = %s
        ''', (nombre, apellido, email, password_final, id_usuario))
        
       
        
        mysql.connection.commit()
        
        # Actualizar la sesión con los nuevos datos
        session['nombre'] = nombre
        session['apellido'] = apellido
        session['email'] = email
        session['password'] = password_final
        
        flash('Perfil actualizado exitosamente')
        return redirect(url_for('estudiante.perfil'))
        
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo actualizar el perfil: ' + str(e))
        return redirect(url_for('estudiante.perfil'))
    finally:
        if cursor:
            cursor.close()
