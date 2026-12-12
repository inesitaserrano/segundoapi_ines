import json
from pathlib import Path

from flask import Flask, jsonify, request, url_for

# Creación de la aplicación Flask
app = Flask(__name__)
RUTA_CANCIONES = Path(__file__).resolve().parent / "data" / "canciones.json"


def cargar_canciones():
    with RUTA_CANCIONES.open(encoding="utf-8") as fichero:
        return json.load(fichero)


def parsear_filtros(consulta):
    filtros = []
    clave_actual = None
    partes_valor = []

    for parte in consulta.split():
        if ":" in parte:
            if clave_actual is not None:
                filtros.append((clave_actual, " ".join(partes_valor)))
            clave_actual, valor = parte.split(":", 1)
            if not clave_actual or not valor:
                raise ValueError("Cada filtro debe tener el formato clave:valor.")
            partes_valor = [valor]
        elif clave_actual is None:
            raise ValueError("Cada filtro debe tener el formato clave:valor.")
        else:
            partes_valor.append(parte)

    if clave_actual is None:
        raise ValueError("El parámetro q debe contener al menos un filtro.")
    filtros.append((clave_actual, " ".join(partes_valor)))
    return filtros


def contiene_texto(valor, texto):
    if isinstance(valor, dict):
        return any(contiene_texto(elemento, texto) for elemento in valor.values())
    if isinstance(valor, list):
        return any(contiene_texto(elemento, texto) for elemento in valor)
    return texto.casefold() in str(valor).casefold()


def coincide_filtro(elemento, clave, texto):
    if isinstance(elemento, dict):
        for nombre, valor in elemento.items():
            if str(nombre).casefold() == clave.casefold() and contiene_texto(valor, texto):
                return True
            if coincide_filtro(valor, clave, texto):
                return True
    elif isinstance(elemento, list):
        return any(coincide_filtro(valor, clave, texto) for valor in elemento)
    return False


@app.route("/", methods=["GET"])
def home():
    ejemplo_canciones = url_for("obtener_canciones")
    ejemplo_filtro = url_for(
        "obtener_canciones",
        q="titulo:GOURMÉ album:LA ORDEN"
    )
    ejemplo_id = url_for("obtener_cancion_id", id=1)

    return f"""<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>METRIKA // API</title>
    <style>
        :root {{
            color-scheme: light;
            --ink: #1c1027;
            --pink: #ff3ca6;
            --pink-light: #ffd5ec;
            --violet: #8e58e8;
            --paper: #fff9fd;
            --silver: #e4dfea;
        }}

        * {{ box-sizing: border-box; }}

        body {{
            margin: 0;
            color: var(--ink);
            background:
                radial-gradient(circle at 12% 9%, #ffffff 0 2px, transparent 3px),
                radial-gradient(circle at 88% 18%, #ffffff 0 2px, transparent 3px),
                linear-gradient(135deg, #f8d8f0, #e6dcff 55%, #ffcfe3);
            background-size: 46px 46px, 58px 58px, auto;
            font-family: Tahoma, Verdana, sans-serif;
        }}

        a {{ color: inherit; }}

        .page {{
            width: min(1120px, calc(100% - 32px));
            margin: 0 auto;
            padding: 22px 0 48px;
        }}

        .topbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            padding: 12px 18px;
            border: 2px solid var(--ink);
            border-radius: 16px;
            background: linear-gradient(90deg, #fff, var(--pink-light));
            box-shadow: 4px 4px 0 var(--violet);
        }}

        .wordmark {{
            color: var(--pink);
            font-size: clamp(1.3rem, 4vw, 2rem);
            font-weight: 1000;
            letter-spacing: .14em;
            text-decoration: none;
            text-shadow: 1px 2px 0 #7b2c82;
        }}

        .topbar p, .eyebrow, .photo-credit {{
            margin: 0;
            font-size: .75rem;
            font-weight: 800;
            letter-spacing: .12em;
            text-transform: uppercase;
        }}

        .hero {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            align-items: center;
            gap: clamp(24px, 5vw, 56px);
            margin: 34px 0 44px;
            padding: clamp(22px, 5vw, 52px);
            overflow: hidden;
            border: 3px solid var(--ink);
            border-radius: 28px;
            background: linear-gradient(145deg, #fff, #fbe9ff 60%, #ffd7eb);
            box-shadow: 8px 8px 0 var(--pink), 14px 14px 0 var(--ink);
        }}

        .eyebrow {{ color: var(--violet); }}

        h1 {{
            margin: 14px 0;
            font-size: clamp(2.6rem, 8vw, 5.8rem);
            line-height: .9;
            letter-spacing: -.07em;
            text-transform: uppercase;
            text-shadow: 3px 3px 0 var(--pink-light);
        }}

        h1 span {{
            display: block;
            color: var(--pink);
            text-shadow: 2px 2px 0 var(--ink);
        }}

        .hero-copy > p:not(.eyebrow) {{
            max-width: 38ch;
            line-height: 1.6;
        }}

        .jump-link, .example-link {{
            display: inline-block;
            border: 2px solid var(--ink);
            border-radius: 999px;
            background: var(--pink);
            color: #fff;
            font-weight: 800;
            text-decoration: none;
            box-shadow: 3px 3px 0 var(--ink);
        }}

        .jump-link {{ margin-top: 10px; padding: 12px 20px; }}
        .jump-link:hover, .example-link:hover {{ background: var(--violet); }}

        .photo-stack {{
            position: relative;
            min-height: 360px;
        }}

        .portrait, .tour-art {{
            position: absolute;
            overflow: hidden;
            margin: 0;
            border: 4px solid #fff;
            outline: 2px solid var(--ink);
            background: var(--ink);
            box-shadow: 5px 6px 0 var(--violet);
        }}

        .portrait {{
            inset: 0 16% 5% 3%;
            transform: rotate(-3deg);
            border-radius: 20px;
        }}

        .portrait img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center 28%;
        }}

        .tour-art {{
            right: 0;
            bottom: 0;
            width: 43%;
            transform: rotate(5deg);
            border-radius: 14px;
        }}

        .tour-art img {{ display: block; width: 100%; height: auto; }}

        .photo-credit {{
            position: absolute;
            right: 0;
            bottom: -27px;
            color: #594667;
            font-size: .62rem;
            letter-spacing: .04em;
        }}

        .section-heading {{
            display: flex;
            align-items: end;
            justify-content: space-between;
            gap: 12px;
            margin: 0 0 16px;
        }}

        .section-heading h2 {{
            margin: 0;
            font-size: clamp(1.5rem, 4vw, 2.2rem);
            text-transform: uppercase;
        }}

        .section-heading p {{ margin: 0; font-size: .82rem; }}

        .endpoints {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr));
            gap: 18px;
        }}

        .endpoint-card {{
            padding: 20px;
            border: 2px solid var(--ink);
            border-radius: 18px;
            background: var(--paper);
            box-shadow: 5px 5px 0 var(--violet);
        }}

        .card-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 16px;
        }}

        .method {{
            padding: 6px 12px;
            border: 2px solid var(--ink);
            border-radius: 999px;
            background: var(--pink-light);
            font-size: .8rem;
            font-weight: 900;
        }}

        .card-number {{ color: var(--violet); font-weight: 900; }}

        dl {{ margin: 0; }}
        dt {{
            margin-top: 14px;
            color: #72438d;
            font-size: .7rem;
            font-weight: 900;
            letter-spacing: .1em;
            text-transform: uppercase;
        }}
        dd {{ margin: 5px 0 0; line-height: 1.5; }}
        code {{ overflow-wrap: anywhere; font-size: .95rem; }}
        .examples {{ display: grid; justify-items: start; gap: 9px; }}
        .example-link {{ padding: 8px 13px; font-size: .85rem; }}

        footer {{
            margin-top: 36px;
            padding-top: 14px;
            border-top: 2px dashed #8d68ad;
            color: #594667;
            font-size: .75rem;
            text-align: center;
        }}

        @media (max-width: 700px) {{
            .hero {{ grid-template-columns: 1fr; }}
            .photo-stack {{ min-height: 310px; }}
            .section-heading {{ align-items: start; flex-direction: column; }}
        }}

        @media (prefers-reduced-motion: no-preference) {{
            .jump-link, .example-link {{ transition: transform .15s ease, background-color .15s ease; }}
            .jump-link:hover, .example-link:hover {{ transform: translateY(-2px); }}
        }}
    </style>
</head>
<body>
    <div class="page">
        <header class="topbar">
            <a class="wordmark" href="{url_for('home')}">METRIKA</a>
            <p>Y2K pop-goth glam // API</p>
        </header>

        <main>
            <section class="hero" aria-labelledby="hero-title">
                <div class="hero-copy">
                    <p class="eyebrow">★ archivo digital · edición 2000 ★</p>
                    <h1 id="hero-title">Metrika <span>API</span></h1>
                    <p>Brillo, actitud y discografía en un solo lugar. Explora las canciones y prueba los endpoints.</p>
                    <a class="jump-link" href="#endpoints">Entrar al índice ↓</a>
                </div>
                <div class="photo-stack" aria-label="Fotografías promocionales de Metrika">
                    <figure class="portrait">
                        <img
                            src="https://framerusercontent.com/images/gh4RCLNY5diItNyoEYT7uZuA4.png?scale-down-to=1024&amp;width=1200&amp;height=797"
                            alt="Retrato promocional de Metrika, publicado en su web oficial"
                        >
                    </figure>
                    <figure class="tour-art">
                        <img
                            src="https://framerusercontent.com/images/gh4RCLNY5diItNyoEYT7uZuA4.png?scale-down-to=1024&amp;width=1200&amp;height=797"
                            alt="Segundo recorte del retrato promocional de Metrika"
                        >
                    </figure>
                    <a class="photo-credit" href="https://www.madrefundadora.com/">Imágenes: web oficial de Metrika</a>
                </div>
            </section>

            <section id="endpoints" aria-labelledby="endpoints-title">
                <div class="section-heading">
                    <h2 id="endpoints-title">Índice de endpoints</h2>
                    <p>Elige una ruta y lánzate ✦</p>
                </div>
                <div class="endpoints">
                    <article class="endpoint-card">
                        <div class="card-top"><span class="method">GET</span><span class="card-number">01</span></div>
                        <dl>
                            <dt>Descripción</dt>
                            <dd>Muestra este índice de endpoints.</dd>
                            <dt>Ruta</dt>
                            <dd><code>/</code></dd>
                            <dt>Ejemplo de uso</dt>
                            <dd><a class="example-link" href="{url_for('home')}">Abrir índice</a></dd>
                        </dl>
                    </article>
                    <article class="endpoint-card">
                        <div class="card-top"><span class="method">GET</span><span class="card-number">02</span></div>
                        <dl>
                            <dt>Descripción</dt>
                            <dd>Devuelve todas las canciones o las que coincidan con los filtros de q.</dd>
                            <dt>Ruta</dt>
                            <dd><code>/lametrika</code></dd>
                            <dt>Ejemplo de uso</dt>
                            <dd class="examples">
                                <a class="example-link" href="{ejemplo_canciones}">Sin parámetro q</a>
                                <a class="example-link" href="{ejemplo_filtro}">Con q: título GOURMÉ + álbum LA ORDEN</a>
                            </dd>
                        </dl>
                    </article>
                    <article class="endpoint-card">
                        <div class="card-top"><span class="method">GET</span><span class="card-number">03</span></div>
                        <dl>
                            <dt>Descripción</dt>
                            <dd>Devuelve la canción que coincida con el ID indicado.</dd>
                            <dt>Ruta</dt>
                            <dd><code>/lametrika/&lt;id&gt;</code></dd>
                            <dt>Ejemplo de uso</dt>
                            <dd><a class="example-link" href="{ejemplo_id}">Canción con ID 1</a></dd>
                        </dl>
                    </article>
                </div>
            </section>
        </main>
        <footer>Hecho para fans de los sintetizadores, el gloss y los datos bien filtrados ✦</footer>
    </div>
</body>
</html>"""


# Definición de la ruta (/lametrika) con un método GET
@app.route('/lametrika', methods=['GET'])
def obtener_canciones():
    canciones = cargar_canciones()
    consulta = request.args.get("q")
    if consulta is None:
        return jsonify(canciones)

    try:
        filtros = parsear_filtros(consulta)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    canciones_filtradas = [
        cancion
        for cancion in canciones
        if all(coincide_filtro(cancion, clave, texto) for clave, texto in filtros)
    ]
    return jsonify(canciones_filtradas)


@app.route('/lametrika/<int:id>', methods=['GET'])
def obtener_cancion_id(id):
    cancion = next(
        (cancion for cancion in cargar_canciones() if cancion["id"] == id),
        None
    )
    if cancion is None:
        return jsonify({"error": "Canción no encontrada"}), 404
    return jsonify(cancion)


if __name__ == '__main__':
    app.run(debug=True, port=5000)