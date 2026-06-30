// ── Datos del servidor (inyectados por Jinja2 en atributos data-* de juego.html) ──
const _datosEl = document.getElementById('datos-servidor');
const MAPA  = JSON.parse(_datosEl.dataset.mapa);
const NIVEL = parseInt(_datosEl.dataset.nivel);

// ── Modo de juego: 'manual' | 'dfs' ──
let modo = 'manual';

// ── Estado compartido ──
let posActual = null;   // [fila, col] del personaje

// ── Estado del modo DFS ──
let pasos = [];
let rutaCritica = [];
let resueltoGlobal = false;
let animacionTimeout = null;
let pilaSimulada = 0;

// ── Estado del modo manual ──
let pasosManual = 0;
let juegoTerminado = false;

// ──────────────────────────────────────────────────────────
// TABLERO
// ──────────────────────────────────────────────────────────

function construirTablero() {
    const tablero = document.getElementById('tablero');
    tablero.innerHTML = '';
    tablero.style.gridTemplateColumns = `repeat(${MAPA.columnas}, 40px)`;

    for (let f = 0; f < MAPA.filas; f++) {
        for (let c = 0; c < MAPA.columnas; c++) {
            const celda = document.createElement('div');
            celda.classList.add('celda');
            celda.id = `celda-${f}-${c}`;
            celda.classList.add(MAPA.grid[f][c] === 1 ? 'pared' : 'libre');
            tablero.appendChild(celda);
        }
    }

    getCelda(MAPA.inicio[0], MAPA.inicio[1]).classList.add('inicio');
    getCelda(MAPA.salida[0], MAPA.salida[1]).classList.add('salida');
}

function getCelda(fila, col) {
    return document.getElementById(`celda-${fila}-${col}`);
}

function colocarPersonaje(fila, col) {
    const anterior = document.querySelector('.personaje');
    if (anterior) anterior.remove();
    const celda = getCelda(fila, col);
    const punto = document.createElement('div');
    punto.classList.add('personaje');
    celda.appendChild(punto);
    posActual = [fila, col];
}

// ──────────────────────────────────────────────────────────
// MODO MANUAL
// ──────────────────────────────────────────────────────────

const TECLAS = {
    ArrowUp:    [-1,  0],
    ArrowDown:  [ 1,  0],
    ArrowLeft:  [ 0, -1],
    ArrowRight: [ 0,  1],
    w: [-1,  0],
    s: [ 1,  0],
    a: [ 0, -1],
    d: [ 0,  1],
    W: [-1,  0],
    S: [ 1,  0],
    A: [ 0, -1],
    D: [ 0,  1],
};

function iniciarModoManual() {
    pasosManual = 0;
    juegoTerminado = false;
    construirTablero();
    colocarPersonaje(MAPA.inicio[0], MAPA.inicio[1]);
    setEstado('Usa ← → ↑ ↓  o  W A S D para moverte', '');
    actualizarLabelsPanel('manual');
    actualizarPanelManual();

    document.getElementById('btn-resolver').style.display = 'none';
    document.getElementById('btn-reiniciar').disabled = false;
    document.getElementById('div-velocidad').style.display = 'none';
}

function moverManual(df, dc) {
    if (juegoTerminado || modo !== 'manual') return;

    const [f, c] = posActual;
    const nf = f + df;
    const nc = c + dc;

    // Validar límites y pared
    if (nf < 0 || nf >= MAPA.filas || nc < 0 || nc >= MAPA.columnas) return;
    if (MAPA.grid[nf][nc] === 1) return;

    // Marcar celda anterior como visitada (excepto inicio/salida)
    const celdaAnterior = getCelda(f, c);
    if (!celdaAnterior.classList.contains('inicio') && !celdaAnterior.classList.contains('salida')) {
        celdaAnterior.classList.add('visitada');
    }

    colocarPersonaje(nf, nc);
    pasosManual++;
    actualizarPanelManual();

    // Victoria
    if (nf === MAPA.salida[0] && nc === MAPA.salida[1]) {
        juegoTerminado = true;
        setEstado(`✓ ¡Llegaste! — ${pasosManual} pasos`, 'exito');
    }
}

function actualizarPanelManual() {
    document.getElementById('info-pasos').textContent = pasosManual;
    document.getElementById('info-progreso').textContent = posActual
        ? `(${posActual[0]}, ${posActual[1]})`
        : '—';
    document.getElementById('info-ruta').textContent = '—';
    document.getElementById('info-pila').textContent = '—';
}

// Cambia los textos de las etiquetas del panel según el modo activo
function actualizarLabelsPanel(modoActivo) {
    if (modoActivo === 'manual') {
        document.getElementById('lbl-pasos').textContent    = 'Tus pasos:';
        document.getElementById('lbl-progreso').textContent = 'Posición:';
        document.getElementById('lbl-pila').textContent     = 'Tamaño pila:';
    } else {
        document.getElementById('lbl-pasos').textContent    = 'Ops. DFS:';
        document.getElementById('lbl-progreso').textContent = 'Animación:';
        document.getElementById('lbl-pila').textContent     = 'Tamaño pila:';
    }
}

document.addEventListener('keydown', function (e) {
    if (modo !== 'manual') return;
    const dir = TECLAS[e.key];
    if (!dir) return;
    e.preventDefault();  // evita scroll de página con flechas
    moverManual(dir[0], dir[1]);
});

// ──────────────────────────────────────────────────────────
// MODO DFS
// ──────────────────────────────────────────────────────────

function iniciarModoDFS() {
    construirTablero();
    posActual = null;
    pasos = [];
    rutaCritica = [];
    resueltoGlobal = false;
    pilaSimulada = 0;

    actualizarLabelsPanel('dfs');
    document.getElementById('btn-resolver').style.display = '';
    document.getElementById('btn-resolver').disabled = false;
    document.getElementById('btn-reiniciar').disabled = true;
    document.getElementById('div-velocidad').style.display = '';
    setEstado('Presiona "Resolver con DFS" para iniciar el algoritmo', '');

    document.getElementById('info-pasos').textContent = '—';
    document.getElementById('info-progreso').textContent = '—';
    document.getElementById('info-ruta').textContent = '—';
    document.getElementById('info-pila').textContent = '—';
}

async function resolverLaberinto() {
    document.getElementById('btn-resolver').disabled = true;
    setEstado('Ejecutando DFS en el servidor...', '');

    try {
        const response = await fetch(`/api/resolver/${NIVEL}`);
        const data = await response.json();

        pasos = data.pasos;
        rutaCritica = data.ruta_critica;
        resueltoGlobal = data.resuelto;

        document.getElementById('info-pasos').textContent = data.total_pasos;
        document.getElementById('info-ruta').textContent =
            data.resuelto ? (data.longitud_ruta - 1) + ' pasos' : 'Sin solución';

        colocarPersonaje(MAPA.inicio[0], MAPA.inicio[1]);
        animarPasos(0);
        document.getElementById('btn-reiniciar').disabled = false;

    } catch (e) {
        setEstado('Error al conectar con el servidor.', 'fallo');
        document.getElementById('btn-resolver').disabled = false;
    }
}

function animarPasos(indice) {
    if (indice >= pasos.length) {
        if (resueltoGlobal) {
            mostrarRutaCritica();
        } else {
            setEstado('✗ No hay camino posible — la pila quedó vacía', 'fallo');
        }
        return;
    }

    const paso = pasos[indice];
    const [fila, col] = paso.coord;
    const celda = getCelda(fila, col);

    if (paso.tipo === 'push') {
        celda.classList.add('visitada');
        colocarPersonaje(fila, col);
        pilaSimulada++;
        setEstado(`Avanzando → (${fila}, ${col})`, '');
    } else if (paso.tipo === 'pop') {
        celda.classList.add('visitada');
        if (paso.retrocede_a) {
            colocarPersonaje(paso.retrocede_a[0], paso.retrocede_a[1]);
        }
        pilaSimulada--;
        setEstado(`Retrocediendo ← (${fila}, ${col}) — callejón sin salida`, '');
    }

    document.getElementById('info-progreso').textContent = `${indice + 1} / ${pasos.length}`;
    document.getElementById('info-pila').textContent = pilaSimulada;

    const sliderVal = parseInt(document.getElementById('vel').value);
    const delay = 510 - sliderVal;
    animacionTimeout = setTimeout(() => animarPasos(indice + 1), delay);
}

function mostrarRutaCritica() {
    rutaCritica.forEach(coord => {
        const celda = getCelda(coord[0], coord[1]);
        celda.classList.remove('visitada');
        celda.classList.add('ruta');
    });
    getCelda(MAPA.inicio[0], MAPA.inicio[1]).classList.add('inicio');
    getCelda(MAPA.salida[0], MAPA.salida[1]).classList.add('salida');
    colocarPersonaje(MAPA.salida[0], MAPA.salida[1]);
    setEstado(`✓ ¡Salida encontrada! Ruta crítica: ${rutaCritica.length - 1} pasos`, 'exito');
}

// ──────────────────────────────────────────────────────────
// CONTROLES COMPARTIDOS
// ──────────────────────────────────────────────────────────

function reiniciar() {
    if (animacionTimeout) clearTimeout(animacionTimeout);
    if (modo === 'manual') {
        iniciarModoManual();
    } else {
        iniciarModoDFS();
    }
}

function toggleModo() {
    if (animacionTimeout) clearTimeout(animacionTimeout);
    modo = (modo === 'manual') ? 'dfs' : 'manual';

    const btn = document.getElementById('btn-modo');
    if (modo === 'manual') {
        btn.textContent = '🤖 Ver DFS';
        iniciarModoManual();
    } else {
        btn.textContent = '🎮 Jugar';
        iniciarModoDFS();
    }
}

// ── Slider de velocidad ──
document.getElementById('vel').addEventListener('input', function () {
    const v = parseInt(this.value);
    let label;
    if (v >= 400)      label = 'muy rápido';
    else if (v >= 300) label = 'rápido';
    else if (v >= 150) label = 'normal';
    else               label = 'lento';
    document.getElementById('vel-label').textContent = label;
});

function setEstado(texto, clase) {
    const el = document.getElementById('estado');
    el.textContent = texto;
    el.className = clase;
}

// ── Inicializar en modo manual ──
iniciarModoManual();
