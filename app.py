from flask import Flask, redirect, render_template, request, url_for, flash

import sqlite3

app = Flask(__name__)
app.secret_key = 'Unaclavesecreta'


def get_db_conecction():

    conn = sqlite3.connect("instituto.db")
    conn.row_factory = sqlite3.Row
    return conn



@app.route('/')
def index():
    return redirect(url_for("estudiantes"))


@app.route('/estudiantes')
def estudiantes():
    conn = get_db_conecction()
    estudiantes = conn.execute("SELECT * FROM alumnos").fetchall()
    conn.close()
    return render_template('estudiantes.html', estudiantes = estudiantes)

@app.route('/estudiantes/nuevo', methods=['GET','POST'])
def nuevo_estudiante():
    conn = get_db_conecction()

    if request.method =="POST":
        nombres = request.form['nombres']
        apellidos = request.form['apellidos']
        fecha_nac = request.form['fecha_nac']

        conn.execute("""
            INSERT INTO alumnos(nombre,apellifos,fecha_nacimiento)
            VALUES (?,?,?)
        """,(nombres,apellidos, fecha_nac))
        conn.commit()
        conn.close()

        return redirect(url_for('estudiantes'))
    return render_template("form_estudiante.html")
    
@app.route('/estudiantes/editar/<int:id>',methods=['POST','GET'])
def editar_estudiante(id):
    conn = get_db_conecction()

    estudiante = conn.execute("SELECT * FROM alumnos WHERE id = ?",(id,)).fetchone()
    conn.commit()
    conn.close()

    if request.method=="POST":
        conn =get_db_conecction()
        nombres = request.form['nombres']
        apellidos = request.form['apellidos']
        fecha_nac = request.form['fecha_nac']

        conn.execute("""
        UPDATE alumnos SET nombre = ?, apellifos=?, fecha_nacimiento=?
        WHERE id = ?
        """,(nombres,apellidos,fecha_nac,id))
        conn.commit()
        conn.close()
        return redirect(url_for('estudiantes'))
    return render_template("form_estudiante.html",estudiante =estudiante)

@app.route('/estudiantes/eliminar/<int:id>',methods=['POST','GET'])
def eliminar_estudiante(id):
    conn = get_db_conecction()
    conn.execute("DELETE FROM alumnos WHERE id = ?",(id,))
    conn.commit()
    conn.close()
    return redirect(url_for('estudiantes'))

@app.route("/cursos")
def cursos():
    conn = get_db_conecction()
    cursos = conn.execute("SELECT * FROM cursos").fetchall()
    conn.close()

    return render_template('cursos.html',cursos=cursos)

@app.route("/curso/nuevo", methods = ['GET','POST'])
def nuevo_curso():
    if request.method == "POST":
        #Leer contenido del formulario
        descripcion = request.form['descripcion']
        horas = request.form['horas']

        conn = get_db_conecction()

        conn.execute("INSERT INTO CURSOS (descripcion, horas) VALUES (?,?)",
        (descripcion,horas))

        conn.commit()
        conn.close()

        flash('Curso agregado correctamente', 'success')

        return redirect(url_for('cursos'))

    return render_template('form_curso.html')

@app.route('/curso/editar/<int:id>',methods=['GET','POST'])
def editar_curso(id):
    conn = get_db_conecction()
    curso = conn.execute("SELECT * FROM cursos WHERE id = ?",(id,)).fetchone()
    if request.method=='POST':
        descripcion = request.form['descripcion']
        horas = request.form['horas']

        conn.execute("UPDATE cursos SET descripcion = ?, horas= ? WHERE id = ?",(descripcion,horas,id))
        conn.commit()
        conn.close()
        flash('Curso actualizado','sucess')
        return redirect(url_for('cursos'))
    return render_template('form_curso.html',curso=curso)

@app.route('/curso/eliminar/<int:id>')
def eliminar_curso(id):
    conn = get_db_conecction()
    conn.execute("DELETE FROM cursos WHERE id = ?",(id,))
    conn.commit()
    conn.close()

    flash("Curso eliminado", 'success')
    return redirect(url_for('cursos'))

@app.route('/inscripciones')
def inscripciones():
    conn=get_db_conecction()
    inscripciones = conn.execute(
        """
        SELECT 
            i.id, 
            i.fecha, 
            e.nombre||' '||e.apellifos as estudiante, 
            c.descripcion as curso
        FROM inscripciones i 
        JOIN alumnos e ON i.estudiante_id = e.id
        JOIN cursos c ON i.curso_id = c.id;

        """
    ).fetchall()
    conn.close()
    return render_template('inscripciones.html', inscripciones=inscripciones)

@app.route("/inscripcion/nuevo", methods=['GET','POST'])
def nueva_inscripcion():
    conn=get_db_conecction()
    #En este caso de que sea POST, consolidar la inscricion
    if request.method=='POST':
        fecha = request.form['fecha']
        estudiante_id = request.form['estudiante_id']
        curso_id = request.form['curso_id']

        conn.execute(
            """
            INSERT INTO inscripciones(fecha, estudiante_id, curso_id)
            VALUES(?,?,?)
            """,(fecha,estudiante_id,curso_id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('inscripciones'))
    #En el caso de GET enviar datos para mostrar el fromulario de inscripcion
    estudiantes = conn.execute(
        """
        SELECT id, concat(nombre, ' ', apellifos) AS nombre
        FROM alumnos
        """
    ).fetchall()
    cursos = conn.execute(
        """
        SELECT id, descripcion FROM cursos
        """
    ).fetchall()
    conn.close()

    return render_template('form_inscripcion.html', estudiantes=estudiantes, cursos=cursos)

@app.route('/inscripcion/editar/<int:id>', methods=['POST','GET'])
def editar_inscripcion(id):
    conn = get_db_conecction()

    inscripcion = conn.execute("""
        SELECT I.fecha AS fecha, E.id AS estudiante_id, concat(E.nombre,' ',E.apellifos) as nombre,
                            C.id AS curso_id, C.descripcion AS curso
                            FROM inscripciones I 
                            JOIN cursos C ON (I.curso_id=C.id)
                            JOIN alumnos E ON (I.estudiante_id = E.id)
                        WHERE I.id = ?
    """,(id,)).fetchone()

    estudiantes = conn.execute(
        """
        SELECT id, concat(nombre, ' ', apellifos) AS nombre
        FROM alumnos
        """
    ).fetchall()
    cursos = conn.execute(
        """
        SELECT id, descripcion FROM cursos
        """
    ).fetchall()

    conn.commit()
    conn.close()
    if request.method=="POST":
        conn=get_db_conecction()
        fecha = request.form['fecha']
        estudiante_id = request.form['estudiante_id']
        curso_id = request.form['curso_id']

        conn.execute(
            """
            UPDATE inscripciones SET fecha=?, estudiante_id = ?, curso_id=?
            WHERE id =?
            """,(fecha,estudiante_id,curso_id,id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('inscripciones'))

    return render_template("form_inscripcion.html",inscripcion=inscripcion, estudiantes=estudiantes, cursos=cursos)

@app.route('/inscripcion/eliminar/<int:id>')
def eliminar_inscripcion(id):
    conn = get_db_conecction()
    conn.execute("DELETE FROM inscripciones WHERE id = ?",(id,))
    conn.commit()
    conn.close()
    return redirect(url_for('inscripciones'))


if __name__ == "__main__":
    app.run(debug=True)

