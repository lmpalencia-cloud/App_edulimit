import MySQLdb

def get_connection(rol):
    if rol == 'rector':
        return MySQLdb.connect(
            host='localhost',
            user='admin_rector',
            password='Rector2026',
            db='edulimit2'
        )
    elif rol == 'docente':
        return MySQLdb.connect(
            host='localhost',
            user='docente_user',
            password='Docente2026',
            db='edulimit2'
        )
    elif rol == 'estudiante':
        return MySQLdb.connect(
            host='localhost',   
            user='estudiante_user',
            password='Estudiante2026',
            db='edulimit2'
        )