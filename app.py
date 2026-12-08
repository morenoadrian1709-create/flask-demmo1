from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///servicios.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Servicio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    url_endpoint = db.Column(db.String(200), nullable=False)
    estado = db.Column(db.String(30), default="Operativo")  # Operativo, Degradado, Caído
    latencia = db.Column(db.String(20), default="45ms")
    ultima_revision = db.Column(db.String(50), default=datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

with app.app_context():
    db.create_all()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        url_endpoint = request.form.get("url_endpoint")
        estado = request.form.get("estado")
        latencia = request.form.get("latencia", "50ms")

        if nombre and url_endpoint:
            nuevo = Servicio(
                nombre=nombre,
                url_endpoint=url_endpoint,
                estado=estado,
                latencia=latencia,
                ultima_revision=datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            )
            db.session.add(nuevo)
            db.session.commit()
        return redirect(url_for("index"))

    servicios = Servicio.query.order_by(Servicio.id.desc()).all()
    
    # Métricas para el resumen superior
    total = len(servicios)
    operativos = sum(1 for s in servicios if s.estado == "Operativo")
    degradados = sum(1 for s in servicios if s.estado == "Degradado")
    caidos = sum(1 for s in servicios if s.estado == "Caído")

    return render_template("index.html", servicios=servicios, total=total, operativos=operativos, degradados=degradados, caidos=caidos)

@app.route("/cambiar/<int:id>/<nuevo_estado>")
def cambiar_estado(id, nuevo_estado):
    servicio = Servicio.query.get_or_404(id)
    estados_validos = {"operativo": "Operativo", "degradado": "Degradado", "caido": "Caído"}
    if nuevo_estado in estados_validos:
        servicio.estado = estados_validos[nuevo_estado]
        servicio.ultima_revision = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        db.session.commit()
    return redirect(url_for("index"))

@app.route("/eliminar/<int:id>")
def eliminar(id):
    servicio = Servicio.query.get_or_404(id)
    db.session.delete(servicio)
    db.session.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)