// =========================
// BUSCAR
// =========================

async function buscar(){

    let q = document
        .getElementById("busqueda")
        .value

    let res = await fetch(
        `/buscar?q=${q}`
    )

    let canciones = await res.json()

    mostrar(canciones)
}


// =========================
// MOSTRAR
// =========================

function mostrar(canciones){

    let lista =
        document.getElementById("lista")

    lista.innerHTML = ""

    canciones.forEach((c, i) => {

        lista.innerHTML += `

        <div class="card">

            <img
                src="${c.imagen || 'https://i.imgur.com/8Km9tLL.jpg'}"
                alt="album"
                class="cover"
            >

            <div class="info">

                <h2>${c.nombre}</h2>

                <p>${c.artista}</p>

            </div>

            <audio controls>

                <source
                    src="${c.preview}"
                    type="audio/mpeg">

            </audio>

            <div class="acciones">

                <select id="rating${i}">

                    <option value="1">1 ⭐</option>
                    <option value="2">2 ⭐</option>
                    <option value="3">3 ⭐</option>
                    <option value="4">4 ⭐</option>
                    <option value="5">5 ⭐</option>

                </select>

                <button
                    onclick='calificar(
                        ${JSON.stringify(c)},
                        ${i}
                    )'
                >

                    ❤️ Calificar

                </button>

            </div>

        </div>

        `
    })
}


// =========================
// CALIFICAR
// =========================

async function calificar(c, i){

    let rating = document
        .getElementById(`rating${i}`)
        .value

    c.rating = rating

    let res = await fetch(

        "/calificar",

        {

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify(c)

        }
    )

    let data = await res.json()

    estado(data.mensaje)
}


// =========================
// ENTRENAR
// =========================

async function entrenar(){

    let res = await fetch("/entrenar")

    let data = await res.json()

    estado(data.mensaje)
}


// =========================
// RECOMENDAR
// =========================

async function recomendar(){

    let res = await fetch("/recomendar")

    let canciones = await res.json()

    mostrar(canciones)

    estado("Recomendaciones IA")
}


// =========================
// ESTADO
// =========================

function estado(msg){

    document
        .getElementById("estado")
        .innerText = msg
}