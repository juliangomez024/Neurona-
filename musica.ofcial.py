from flask import Flask, render_template, request, jsonify
import requests
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

app = Flask(__name__)

datos = []
modelo = None
df = None


# =========================
# OBTENER CANCIONES
# =========================

def obtener_canciones(query):

    url = f"https://api.deezer.com/search?q={query}"

    try:

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        data = response.json()

    except Exception as e:

        print("ERROR:", e)

        return []

    canciones = []

    for item in data.get("data", [])[:20]:

        canciones.append({

            "nombre": item.get("title", "Unknown"),

            "artista": item.get(
                "artist", {}
            ).get("name", "Unknown"),

            "genero": str(
                item.get("genre_id", "0")
            ),

            "popularidad": item.get("rank", 0),

            "preview": item.get("preview", ""),

            "imagen": item.get(
                "album", {}
            ).get("cover_xl", ""
            )

        })

    return canciones


# =========================
# PAGINA PRINCIPAL
# =========================

@app.route("/")
def home():

    return render_template("index.html")


# =========================
# BUSCAR
# =========================

@app.route("/buscar")
def buscar():

    query = request.args.get("q")

    if not query:

        return jsonify([])

    canciones = obtener_canciones(query)

    return jsonify(canciones)


# =========================
# CALIFICAR
# =========================

@app.route("/calificar", methods=["POST"])
def calificar():

    global datos

    data = request.json

    data["rating"] = int(data["rating"])

    datos.append(data)

    return jsonify({
        "mensaje": "Canción guardada"
    })


# =========================
# ENTRENAR IA
# =========================

@app.route("/entrenar")
def entrenar():

    global modelo
    global df

    if len(datos) < 5:

        return jsonify({
            "mensaje": "Califica mínimo 5 canciones"
        })

    df = pd.DataFrame(datos)

    df["like"] = df["rating"].apply(
        lambda x: 1 if x >= 3 else 0
    )

    df["genero_cod"] = (
        df["genero"]
        .astype("category")
        .cat.codes
    )

    X = df[[
        "popularidad",
        "genero_cod"
    ]]

    y = df["like"]

    modelo = RandomForestClassifier(
        n_estimators=100
    )

    modelo.fit(X, y)

    return jsonify({
        "mensaje": "IA entrenada correctamente"
    })


# =========================
# RECOMENDAR
# =========================

@app.route("/recomendar")
def recomendar():

    global modelo
    global df

    if modelo is None:

        return jsonify([])

    favoritas = [

        c for c in datos

        if c["rating"] >= 4

    ]

    recomendaciones = []

    vistos = set()

    for fav in favoritas:

        nuevas = obtener_canciones(
            fav["artista"]
        )

        for c in nuevas:

            clave = c["nombre"] + c["artista"]

            if clave in vistos:
                continue

            vistos.add(clave)

            if c["genero"] in df["genero"].values:

                genero_cod = df[
                    df["genero"] == c["genero"]
                ]["genero_cod"].iloc[0]

            else:

                genero_cod = 0

            entrada = pd.DataFrame([{

                "popularidad":
                c["popularidad"],

                "genero_cod":
                genero_cod

            }])

            pred = modelo.predict(entrada)

            if pred[0] == 1:

                recomendaciones.append(c)

    return jsonify(recomendaciones)


# =========================
# INICIAR
# =========================

if __name__ == "__main__":

    app.run(debug=True)