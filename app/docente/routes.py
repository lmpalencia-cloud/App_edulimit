from . import docente
from flask import flash, render_template, session   
from flask import request, redirect, url_for

from app import mysql
@docente.route('/register', methods=['GET'])
def register_docente():
    return render_template('docente/register.html')

@docente.route('/guardar', methods=['POST'])
def guardar_docente():  
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    password = request.form['password']
    especialidad = request.form['especialidad']
    rol = 'docente'
    cursor = mysql.connection.cursor()
    try:

        cursor.execute(
        'SELECT id_usuario FROM usuario WHERE email = %s',
        (email,)
        )

        if cursor.fetchone():
            flash('Este correo ya está registrado')
            return redirect(url_for('docente.register_docente'))
        cursor.execute('''
        INSERT INTO usuario (nombre, apellido, email, password, rol)
        VALUES (%s, %s, %s, %s, %s)
        ''', (nombre, apellido, email, password, rol))

        id_usuario = cursor.lastrowid
        cursor.execute('''
            INSERT INTO docente (id_usuario, especialidad)
            VALUES (%s, %s)
        ''', (id_usuario, especialidad))
        mysql.connection.commit()
        
        flash('Registro exitoso, inicia sesión')
        return redirect(url_for('docente.register_docente'))
    except Exception as e:
        mysql.connection.rollback()
       
        flash(str(e))
        return redirect(url_for('docente.register_docente'))
    finally:        
        cursor.close()

@docente.route('/dashboard')
def dashboard():
    id_usuario = session['id_usuario']
    cursor = mysql.connection.cursor()
    cursor.execute('select d.especialidad, m.nombre_materia, c.grado from usuario u join docente d on u.id_usuario=d.id_usuario join materia m on d.id_usuario=m.id_usuario join curso c on m.id_curso  = c.id_curso where u.id_usuario= %s', (id_usuario,))
    cursos = cursor.fetchall()

    cursor.execute('''
        SELECT u.nombre, u.apellido, c.grado, m.nombre_materia, u.id_usuario
        FROM usuario u
        JOIN estudiante e ON u.id_usuario = e.id_usuario
        JOIN curso c ON e.id_curso = c.id_curso
        JOIN materia m ON c.id_curso = m.id_curso
        WHERE m.id_usuario = %s
        GROUP BY u.id_usuario, u.nombre, u.apellido, c.grado, m.nombre_materia         
    ''', (id_usuario,))
    estudiantes = cursor.fetchall()

    cursor.execute('''
        SELECT r.titulo, r.tipo_archivo, r.url_acceso, m.nombre_materia, r.id_recurso
        FROM recurso_educativo r
        JOIN materia_recurso mr
        ON r.id_recurso = mr.id_recurso
        JOIN materia m
        ON mr.id_materia = m.id_materia
        WHERE m.id_usuario = %s
        ''', (id_usuario,))

    materiales = cursor.fetchall()
    cursor.execute('''
        SELECT t.titulo, t.descripcion, t.id_tarea
        FROM tarea t
        JOIN materia m
        ON t.id_materia = m.id_materia
        WHERE m.id_usuario = %s
        ''', (id_usuario,))

    actividades = cursor.fetchall()
    
    cursor.execute('''
        SELECT id_materia, nombre_materia
        FROM materia
        WHERE id_usuario = %s
    ''', (id_usuario,))
    materias = cursor.fetchall()
    cursor.close()
    return render_template('docente/dashboard.html', cursos=cursos, estudiantes=estudiantes, materiales=materiales, actividades=actividades, materias=materias)


#STORED PROCEDURE

@docente.route('/promedio/<int:id_usuario>')
def promedio_estudiante(id_usuario):
    cursor = mysql.connection.cursor()
    try:
        cursor.callproc('sp_promedio_estudiante', (id_usuario, 0))
        #obtener el parametro OUT
        cursor.execute('SELECT @_sp_promedio_estudiante_1')
        promedio = cursor.fetchone()[0]
        cursor.close()
        return render_template('docente/promedio.html', promedio=promedio)
    except Exception as e:
        flash('ERROR: No se pudo calcular el promedio: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:        
        cursor.close()

@docente.route('/agregar_actividad', methods=['POST'])
def agregar_actividad():
    try:
        id_usuario = session['id_usuario']
        titulo = request.form.get('titulo', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        fecha_entrega = request.form.get('fecha_entrega', '').strip()
        id_materia = request.form.get('id_materia', '').strip()
        
        # Validaciones
        if not titulo or not descripcion or not fecha_entrega or not id_materia:
            flash('ERROR: Todos los campos son requeridos')
            return redirect(url_for('docente.dashboard'))
        
        cursor = mysql.connection.cursor()
        cursor.execute('''
        INSERT INTO tarea (titulo, descripcion, fecha_entrega, id_materia)
        VALUES (%s, %s, %s, %s)
        ''', (titulo, descripcion, fecha_entrega, id_materia))

        mysql.connection.commit()
        cursor.close()
        flash('Actividad agregada exitosamente')
        return redirect(url_for('docente.dashboard'))
        
    except Exception as e:
        flash('ERROR: No se pudo agregar la actividad: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:        
        cursor.close()

@docente.route('/agregar_recurso_educativo', methods=['POST'])
def agregar_material():
    cursor = None
    try:
        titulo = request.form.get('titulo', '').strip()
        tipo_archivo = request.form.get('tipo_archivo', '').strip()
        url_acceso = request.form.get('url_acceso', '').strip()
        id_materia = request.form.get('id_materia', '').strip()

        if not titulo or not tipo_archivo or not url_acceso or not id_materia:
            flash('ERROR: Todos los campos son requeridos')
            return redirect(url_for('docente.dashboard'))

        cursor = mysql.connection.cursor()

        # Primer INSERT - recurso_educativo
        cursor.execute('''
            INSERT INTO recurso_educativo (titulo, tipo_archivo, url_acceso)
            VALUES (%s, %s, %s)
        ''', (titulo, tipo_archivo, url_acceso))

        # Obtener el id generado
        id_recurso = cursor.lastrowid

        # Segundo INSERT - materia_recurso
        cursor.execute('''
            INSERT INTO materia_recurso (id_materia, id_recurso)
            VALUES (%s, %s)
        ''', (id_materia, id_recurso))

        mysql.connection.commit()
        flash('Material agregado exitosamente')
        return redirect(url_for('docente.dashboard'))

    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo agregar el material: ' + str(e))
        return redirect(url_for('docente.dashboard'))

    finally:
        if cursor:
            cursor.close()
        
@docente.route('/top_5_estudiantes')
def top_5_estudiantes():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT c.grado, u.nombre, u.apellido, AVG(cal.nota) as promedio, m.nombre_materia as Materia
            FROM usuario u
            JOIN estudiante e ON u.id_usuario = e.id_usuario
            JOIN curso c ON e.id_curso = c.id_curso 
            JOIN materia m ON c.id_curso = m.id_curso 
            JOIN tarea t ON m.id_materia = t.id_materia 
            JOIN calificacion cal ON t.id_tarea = cal.id_tarea 
            WHERE m.id_usuario = %s
            GROUP BY u.id_usuario, c.grado, u.nombre, u.apellido, m.nombre_materia
            ORDER BY promedio DESC
            LIMIT 5 
        ''', (id_usuario,))
        estudiantes = cursor.fetchall()
        return render_template('docente/top_5_estudiantes.html', estudiantes=estudiantes)
    except Exception as e:
        flash('ERROR: No se pudo cargar el ranking: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/asistencia_mensual')
def asistencia_mensual():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("""
        SELECT c.grado, u.nombre, u.apellido, m.nombre_materia,
            SUM(CASE WHEN a.estado = 'Asistio' THEN 1 ELSE 0 END) as asistencias,
            SUM(CASE WHEN a.estado = 'Falto' THEN 1 ELSE 0 END) as faltas,
            SUM(CASE WHEN a.estado = 'Excusa' THEN 1 ELSE 0 END) as excusas
        FROM usuario u
        JOIN estudiante e ON u.id_usuario = e.id_usuario
        JOIN curso c ON e.id_curso = c.id_curso 
        JOIN materia m ON c.id_curso = m.id_curso 
        JOIN asistencia a ON e.id_usuario = a.id_usuario 
        WHERE m.id_usuario = %s AND MONTH(a.fecha) = MONTH(CURRENT_DATE())
        GROUP BY u.id_usuario, c.grado, u.nombre, u.apellido, m.nombre_materia
        ORDER BY asistencias DESC
        """, (id_usuario,))
        asistencia_data = cursor.fetchall()
        return render_template('docente/reporte_asistencia.html', asistencia_data=asistencia_data)
    except Exception as e:
         flash('ERROR: No se pudo cargar el reporte de asistencia: ' + str(e))
         return redirect(url_for('docente.dashboard'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/eliminar_actividad/<int:id_tarea>')
def eliminar_actividad(id_tarea):
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT t.id_tarea
            FROM tarea t
            JOIN materia m ON t.id_materia = m.id_materia
            WHERE t.id_tarea = %s AND m.id_usuario = %s
        ''', (id_tarea, id_usuario))
        
        if not cursor.fetchone():
            flash('ERROR: No tienes permiso para eliminar esta actividad')
            return redirect(url_for('docente.dashboard'))
        
        cursor.execute('DELETE FROM tarea WHERE id_tarea = %s', (id_tarea,))
        mysql.connection.commit()
        flash('Actividad eliminada exitosamente')
        return redirect(url_for('docente.dashboard'))
        
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo eliminar la actividad: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/eliminar_material/<int:id_recurso>')
def eliminar_material(id_recurso):
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        # Verificar que el material pertenece a este docente
        cursor.execute('''
            SELECT r.id_recurso
            FROM recurso_educativo r
            JOIN materia_recurso mr ON r.id_recurso = mr.id_recurso
            JOIN materia m ON mr.id_materia = m.id_materia
            WHERE r.id_recurso = %s AND m.id_usuario = %s
        ''', (id_recurso, id_usuario))
        
        if not cursor.fetchone():
            flash('ERROR: No tienes permiso para eliminar este material')
            return redirect(url_for('docente.dashboard'))
        
        # Eliminar relación en materia_recurso
        cursor.execute('DELETE FROM materia_recurso WHERE id_recurso = %s', (id_recurso,))
        # Eliminar recurso
        cursor.execute('DELETE FROM recurso_educativo WHERE id_recurso = %s', (id_recurso,))
        
        mysql.connection.commit()
        flash('Material eliminado exitosamente')
        return redirect(url_for('docente.dashboard'))
        
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo eliminar el material: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/perfil')
def perfil():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT u.nombre, u.apellido, u.email, d.especialidad
            FROM usuario u
            JOIN docente d ON u.id_usuario = d.id_usuario
            WHERE u.id_usuario = %s
        ''', (id_usuario,))
        datos = cursor.fetchone()
        return render_template('docente/perfil.html', datos=datos)
    except Exception as e:
        flash('ERROR: No se pudo cargar el perfil: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/actualizar_perfil', methods=['POST'])
def actualizar_perfil():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        nombre = request.form.get('nombre', '').strip()
        apellido = request.form.get('apellido', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password_actual', '').strip()
        password_nueva = request.form.get('password_nueva', '').strip()
        especialidad = request.form.get('especialidad', '').strip()
        
        if not nombre or not apellido or not email or not especialidad or not password:
            flash('ERROR: Todos los campos son requeridos')
            return redirect(url_for('docente.perfil'))
        
        cursor = mysql.connection.cursor()
        
        #verificar contaseña actual
        cursor.execute('SELECT password FROM usuario WHERE id_usuario = %s', (id_usuario,))
        current_password = cursor.fetchone()

        if not current_password or current_password[0] != password:
            flash('ERROR: Contraseña actual incorrecta')
            return redirect(url_for('docente.perfil'))
        
         # Si hay nueva contraseña usarla, si no mantener la actual
        password_final = password_nueva if password_nueva else password
       
        # Actualizar usuario
        cursor.execute('''
            UPDATE usuario
            SET nombre = %s, apellido = %s, email = %s, password = %s
            WHERE id_usuario = %s
        ''', (nombre, apellido, email, password_final, id_usuario))
        
        # Actualizar docente
        cursor.execute('''
            UPDATE docente
            SET especialidad = %s
            WHERE id_usuario = %s
        ''', (especialidad, id_usuario))
        
        mysql.connection.commit()
        
        # Actualizar la sesión con los nuevos datos
        session['nombre'] = nombre
        session['apellido'] = apellido
        session['email'] = email
        session['password'] = password_final
        
        flash('Perfil actualizado exitosamente')
        return redirect(url_for('docente.perfil'))
        
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo actualizar el perfil: ' + str(e))
        return redirect(url_for('docente.perfil'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/registrar_asistencia', methods=['POST'])
def registrar_asistencia():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        id_estudiante = request.form.get('id_usuario', '').strip()
        estado = request.form.get('estado', '').strip()
        
        if not id_estudiante or not estado:
            flash('ERROR: Todos los campos son requeridos')
            return redirect(url_for('docente.dashboard'))
        
        cursor = mysql.connection.cursor()
        
        # Insertar en asistencia
        cursor.execute('''
            INSERT INTO asistencia (id_usuario, fecha, estado)
            VALUES (%s, CURDATE(), %s)
        ''', (id_estudiante, estado))
        
        mysql.connection.commit()
        flash('Asistencia registrada exitosamente')
        return redirect(url_for('docente.dashboard'))
        
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo registrar la asistencia: ' + str(e))
        return redirect(url_for('docente.dashboard'))
    finally:
        if cursor:
            cursor.close()

@docente.route('/eliminar_cuenta', methods=['POST'])
def eliminar_cuenta():
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        # Eliminar primero de docente (FK), luego de usuario
        cursor.execute('DELETE FROM docente WHERE id_usuario = %s', (id_usuario,))
        cursor.execute('DELETE FROM usuario WHERE id_usuario = %s', (id_usuario,))
        mysql.connection.commit()
        session.clear()
        flash('Cuenta eliminada exitosamente')
        return redirect(url_for('auth.index'))
    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR: No se pudo eliminar la cuenta: ' + str(e))
        return redirect(url_for('docente.perfil'))
    finally:
        if cursor:
            cursor.close()