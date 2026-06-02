from . import rector
from flask import flash, render_template, session   
from flask import request, redirect, url_for

from app import mysql

@rector.route('/registro_estudiante')
def registro_estudiante():
    cursor = mysql.connection.cursor()
    cursor.execute('SELECT id_curso, grado FROM curso')
    cursos = cursor.fetchall()
    cursor.close()
    return render_template('rector/register_estudiante.html', cursos=cursos)  # ✅

@rector.route('/dashboard')
def dashboard(): 
    if 'id_usuario' not in session:
        flash('Por favor, inicia sesión para acceder al dashboard del rector.', 'warning')
        return redirect(url_for('auth.login'))
    
    id_usuario = session['id_usuario']
    cursor = mysql.connection.cursor()
    
    # Consulta para obtener el número total de docentes antiguos
    cursor.execute('''SELECT
                    u.id_usuario,
                    u.nombre,
                    u.apellido,
                    d.especialidad,
                    CASE
                        WHEN COUNT(m.id_materia) = 0 THEN 'Sin asignar'
                        ELSE 'Asignado'
                    END AS estado
                    FROM usuario u
                    JOIN docente d
                    ON u.id_usuario = d.id_usuario
                    LEFT JOIN materia m
                    ON d.id_usuario = m.id_usuario
                    GROUP BY u.id_usuario, u.nombre, u.apellido, d.especialidad
                    ORDER BY u.apellido, u.nombre ''')
    total_docentes = cursor.fetchall()
    
    # Consulta para obtener el número total de estudiantes
    cursor.execute('''SELECT
                    u.id_usuario,
                    u.nombre,
                    u.apellido,
                    u.email,
                    c.grado,
                    CASE
                            WHEN e.id_curso IS NULL THEN 'Sin asignar'
                        ELSE 'Asignado'
                    END AS estado
                    FROM usuario u
                    JOIN estudiante e
                    ON u.id_usuario = e.id_usuario
                    LEFT JOIN curso c
                    ON e.id_curso = c.id_curso
                    ORDER BY u.apellido, u.nombre ''')
    total_estudiantes = cursor.fetchall()
    
    # Consulta para obtener el número total de cursos
    cursor.execute('''SELECT
                    c.id_curso,
                    c.grado,
                    c.anio,
                    GROUP_CONCAT(
                    DISTINCT m.nombre_materia
                    ORDER BY m.nombre_materia
                    SEPARATOR ', '
                    ) AS materias
                    FROM curso c
                    LEFT JOIN materia m
                    ON c.id_curso = m.id_curso
                    GROUP BY c.id_curso, c.grado, c.anio
                    ORDER BY c.anio, c.grado ''')
    total_cursos = cursor.fetchall()
    
    # Consulta para obtener el número total de calificaciones registradas
    cursor.execute('''SELECT
                    CONCAT(u.nombre, ' ', u.apellido) AS estudiante,
                    c.grado,
                    m.nombre_materia,
                    CONCAT(ud.nombre, ' ', ud.apellido) AS docente,
                    ROUND(AVG(cal.nota), 2) AS promedio
                    FROM usuario u
                    JOIN estudiante e
                    ON u.id_usuario = e.id_usuario
                    JOIN curso c
                    ON e.id_curso = c.id_curso
                    JOIN calificacion cal
                    ON e.id_usuario = cal.id_usuario
                    JOIN tarea t
                    ON cal.id_tarea = t.id_tarea
                    JOIN materia m
                    ON t.id_materia = m.id_materia
                    JOIN docente d
                    ON m.id_usuario = d.id_usuario
                    JOIN usuario ud
                    ON d.id_usuario = ud.id_usuario
                    GROUP BY
                    u.id_usuario,   
                    c.grado,
                    m.id_materia,
                    ud.id_usuario
                    ORDER BY
                    c.grado,
                    estudiante,
                    m.nombre_materia''')
    total_calificaciones = cursor.fetchall()
    
    cursor.execute('''SELECT
                    u.id_usuario,
                    u.nombre,
                    u.apellido,
                    d.especialidad
                    FROM usuario u
                    JOIN docente d
                    ON u.id_usuario = d.id_usuario
                    LEFT JOIN materia m
                    ON d.id_usuario = m.id_usuario
                    WHERE m.id_materia IS NULL
                    ''')
    docentes_pendientes = cursor.fetchall()

    cursor.execute('''SELECT
                    u.id_usuario,
                    u.nombre,
                    u.apellido,
                    u.email
                    FROM usuario u
                    JOIN estudiante e
                    ON u.id_usuario = e.id_usuario
                    WHERE e.id_curso IS NULL
                    ''')

    estudiantes_pendientes = cursor.fetchall()

    cursor.execute('''SELECT
                    id_curso,
                    grado
                    FROM curso
                    ORDER BY grado
                    ''')
    cursos = cursor.fetchall()

    cursor.execute('''SELECT
                    id_materia,
                    nombre_materia
                    FROM materia
                    WHERE id_usuario IS NULL
                    ORDER BY nombre_materia
                    ''')
    materias_disponibles = cursor.fetchall()

    return render_template('rector/dashboard.html', 
                           total_estudiantes=total_estudiantes,
                           total_docentes=total_docentes,
                           total_cursos=total_cursos,
                           total_calificaciones=total_calificaciones,
                           estudiantes_pendientes=estudiantes_pendientes,
                           docentes_pendientes=docentes_pendientes,
                           cursos=cursos,
                           materias_disponibles=materias_disponibles)

@rector.route('/perfil')
def perfil():
   
    id_usuario = session['id_usuario']
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT u.nombre, u.apellido, u.email
            FROM usuario u
            WHERE u.id_usuario = %s
        ''', (id_usuario,))
        datos = cursor.fetchone()
        if datos:
            return render_template('rector/perfil.html', datos=datos)
        else:
            flash('No se encontraron datos del usuario.', 'error')
            return redirect(url_for('rector.dashboard'))
    except Exception as e:
        flash('ERROR: No se pudo cargar el perfil: ' + str(e), 'error')
        return redirect(url_for('rector.dashboard'))
    finally:
        if cursor:
            cursor.close()

@rector.route('/guardar', methods=['POST'])
def guardar_rector():
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    password = request.form['password']
    
    rol = 'rector'
    cursor = mysql.connection.cursor()
    cursor.execute('INSERT INTO usuario (nombre, apellido, email, password,rol) VALUES (%s, %s, %s, %s, %s)',
                   (nombre, apellido, email, password, rol))
    mysql.connection.commit()
    cursor.close()
    flash('Rector registrado exitosamente')
    return redirect(url_for('rector.dashboard_rector'))

@rector.route('/actualizar', methods=['POST'])
def actualizar_rector():
    id_usuario = request.form['id_usuario']
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    password = request.form['password']
   

    cursor = mysql.connection.cursor()
    cursor.execute('UPDATE usuario SET nombre = %s, apellido = %s, email = %s, password = %s WHERE id_estudiante = %s',
                   (nombre, apellido, email, password, id_usuario))
    mysql.connection.commit()
    cursor.close()

    return redirect(url_for('rector.dashboard_rector'))

@rector.route('/guardar_estudiante', methods=['POST'])
def guardar_estudiante():
    nombre = request.form.get('nombre', '').strip()
    apellido = request.form.get('apellido', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    id_curso = request.form.get('id_curso', '').strip()

    cursor = None
    try:
        cursor = mysql.connection.cursor()
        
        # Verificar que el email no esté registrado
        cursor.execute("SELECT id_usuario FROM usuario WHERE email = %s", (email,))
        if cursor.fetchone():
            flash("El correo ya está registrado", "danger")
            return redirect(url_for('rector.dashboard'))
        
        #  Usar el SP en lugar de INSERT manual
        cursor.callproc('sp_matricular_estudiante', 
                        (nombre, apellido, email, password, id_curso))
        mysql.connection.commit()
        
        flash("Estudiante registrado correctamente", "success")
        return redirect(url_for('rector.dashboard'))

    except Exception as e:
        mysql.connection.rollback()
        flash(f"ERROR: No se pudo registrar el estudiante: {str(e)}", "danger")
        return redirect(url_for('rector.dashboard'))
    finally:
        if cursor:
            cursor.close()
@rector.route('/editar_estudiante/<int:id_usuario>')
def editar_estudiante(id_usuario):
    cursor = None
    try:
        cursor = mysql.connection.cursor()
        cursor.execute('''
            SELECT u.id_usuario, u.nombre, u.apellido, u.email, e.id_curso
            FROM usuario u
            JOIN estudiante e ON u.id_usuario = e.id_usuario
            WHERE u.id_usuario = %s
        ''', (id_usuario,))
        estudiante = cursor.fetchone()

        cursor.execute('SELECT id_curso, grado FROM curso')
        cursos = cursor.fetchall()

        return render_template('rector/editar_estudiante.html', 
                               estudiante=estudiante, cursos=cursos)
    except Exception as e:
        flash('ERROR: ' + str(e))
        return redirect(url_for('rector.dashboard'))
    finally:
        if cursor:
            cursor.close()

@rector.route('/actualizar_estudiante', methods=['POST'])
def actualizar_estudiante():
    id_usuario = request.form['id_usuario']
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    id_curso = request.form['id_curso']

    cursor = None
    try:
        cursor = mysql.connection.cursor()
        
        cursor.execute('''
            UPDATE usuario 
            SET nombre = %s, apellido = %s, email = %s
            WHERE id_usuario = %s
        ''', (nombre, apellido, email, id_usuario))

        cursor.execute('''
            UPDATE estudiante 
            SET id_curso = %s
            WHERE id_usuario = %s
        ''', (id_curso, id_usuario))

        mysql.connection.commit()
        flash('Estudiante actualizado correctamente', 'success')

    except Exception as e:
        mysql.connection.rollback()
        flash('ERROR al actualizar: ' + str(e), 'danger')

    finally:
        if cursor:
            cursor.close()

    return redirect(url_for('rector.dashboard'))    

@rector.route('/asignar_docente', methods=['POST'])
def asignar_docente():

    id_docente = request.form['id_docente']
    id_materia = request.form['id_materia']

    cursor = mysql.connection.cursor()

    try:

        cursor.execute('''
            UPDATE materia
            SET id_usuario = %s
            WHERE id_materia = %s
        ''', (id_docente, id_materia))

        mysql.connection.commit()

        flash('Docente asignado correctamente', 'success')

    except Exception as e:

        mysql.connection.rollback()
        flash(str(e), 'danger')

    finally:
        cursor.close()

    return redirect(url_for('rector.dashboard'))

@rector.route('/asignar_curso', methods=['POST'])
def asignar_curso():
    id_usuario = request.form['id_usuario']
    id_curso = request.form['id_curso']

    cursor = mysql.connection.cursor()

    try:
        cursor.execute('''
            UPDATE estudiante
            SET id_curso = %s
            WHERE id_usuario = %s
        ''', (id_curso, id_usuario))

        mysql.connection.commit()

        flash('Curso asignado correctamente', 'success')

    except Exception as e:
        mysql.connection.rollback()
        flash(str(e), 'danger')

    finally:
        cursor.close()

    return redirect(url_for('rector.dashboard'))

@rector.route('/crear_curso', methods=['POST'])
def crear_curso():
    grado = request.form['grado']
    anio = request.form['anio']

    cursor = mysql.connection.cursor()

    try:
        cursor.execute('''
            INSERT INTO curso(grado, anio)
            VALUES(%s,%s)
        ''', (grado, anio))

        mysql.connection.commit()

        flash('Curso creado correctamente', 'success')

    except Exception as e:
        mysql.connection.rollback()
        flash(str(e), 'danger')

    finally:
        cursor.close()

    return redirect(url_for('rector.dashboard'))

@rector.route('/crear_materia', methods=['POST'])
def crear_materia():

    nombre_materia = request.form['nombre_materia']
    id_curso = request.form['id_curso']

    cursor = mysql.connection.cursor()

    try:

        cursor.execute('''
            INSERT INTO materia
            (nombre_materia,id_curso,id_usuario)
            VALUES(%s,%s,NULL)
        ''', (nombre_materia,id_curso))

        mysql.connection.commit()

        flash('Materia creada correctamente', 'success')

    except Exception as e:

        mysql.connection.rollback()
        flash(str(e), 'danger')

    finally:
        cursor.close()

    return redirect(url_for('rector.dashboard'))
    
@rector.route('/eliminar_estudiante/<int:id_usuario>')
def eliminar_estudiante(id_usuario):

    cursor = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            'DELETE FROM estudiante WHERE id_usuario = %s',
            (id_usuario,)
        )

        cursor.execute(
            'DELETE FROM usuario WHERE id_usuario = %s',
            (id_usuario,)
        )

        mysql.connection.commit()

        flash('Estudiante eliminado correctamente', 'success')

    except Exception as e:

        mysql.connection.rollback()
        flash('ERROR: ' + str(e), 'danger')

    finally:
        if cursor:
            cursor.close()

    return redirect(url_for('rector.dashboard'))

@rector.route('/eliminar_docente/<int:id_usuario>')
def eliminar_docente(id_usuario):

    cursor = None

    try:
        cursor = mysql.connection.cursor()

        # Quitar asignaciones de materias
        cursor.execute('''
            UPDATE materia
            SET id_usuario = NULL
            WHERE id_usuario = %s
        ''', (id_usuario,))

        cursor.execute(
            'DELETE FROM docente WHERE id_usuario = %s',
            (id_usuario,)
        )

        cursor.execute(
            'DELETE FROM usuario WHERE id_usuario = %s',
            (id_usuario,)
        )

        mysql.connection.commit()

        flash('Docente eliminado correctamente', 'success')

    except Exception as e:

        mysql.connection.rollback()
        flash('ERROR: ' + str(e), 'danger')

    finally:
        if cursor:
            cursor.close()

    return redirect(url_for('rector.dashboard'))