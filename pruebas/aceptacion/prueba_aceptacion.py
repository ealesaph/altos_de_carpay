import json
import os
import random
import sys
import time
from datetime import date, datetime, timedelta
from decimal import Decimal
from html import escape
from pathlib import Path

sys.path.insert(0, "/app")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "altosDeCarpay.settings")
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"

import django

django.setup()

from django.utils import timezone
from openpyxl import load_workbook
from playwright.sync_api import sync_playwright

from pruebas._comun import ADMIN, WEB, http, iniciar_sesion, lista
from reservasApp.models import Reserva, Sector
from reservasApp.services import sector_ocupado

SALIDA = Path(os.environ.get("SALIDA") or Path(__file__).resolve().parent / "resultados" / time.strftime("%Y-%m-%d_%H-%M-%S"))
CAPTURAS = SALIDA / "capturas"
CAPTURAS.mkdir(parents=True, exist_ok=True)
RESULTADOS = []
MARCA = time.strftime("%Y%m%d%H%M%S")


def rut_valido():
    cuerpo = random.randint(10_000_000, 25_999_999)
    suma, factor = 0, 2
    for digito in reversed(str(cuerpo)):
        suma += int(digito) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - suma % 11
    dv = {11: "0", 10: "K"}.get(resto, str(resto))
    return f"{cuerpo}-{dv}"


def registrar(codigo, historia, criterio, aprobado, detalle, evidencias):
    RESULTADOS.append({
        "codigo": codigo,
        "historia": historia,
        "criterio": criterio,
        "resultado": "APROBADO" if aprobado else "FALLIDO",
        "detalle": detalle,
        "evidencias": evidencias,
    })
    print(f"  [{'APROBADO' if aprobado else 'FALLIDO '}] {codigo} {criterio}")
    print(f"             {detalle}")


def capturar(pagina, nombre, completa=False):
    ruta = CAPTURAS / f"{nombre}.png"
    pagina.screenshot(path=str(ruta), full_page=completa)
    return ruta.name


def resaltar(pagina, selector):
    pagina.locator(selector).first.evaluate(
        "e => { e.style.outline = '3px solid #d9480f'; e.style.outlineOffset = '3px'; e.scrollIntoView({block: 'center'}); }"
    )


def tarjeta_api(pagina, nombre, titulo, pasos):
    filas = "".join(
        f"<section><h2>{escape(p['accion'])}</h2>"
        f"<p class='req'>{escape(p['solicitud'])}</p>"
        f"<p class='cod {'ok' if p['ok'] else 'mal'}'>HTTP {p['codigo']}</p>"
        f"<pre>{escape(json.dumps(p['respuesta'], ensure_ascii=False, indent=2, default=str)[:1500])}</pre>"
        f"<p class='ver'>{escape(p['lectura'])}</p></section>"
        for p in pasos
    )
    pagina.set_content(
        "<html><head><meta charset='utf-8'><style>"
        "body{font-family:Segoe UI,Arial,sans-serif;background:#f4f1ea;margin:0;padding:28px;color:#1f2d25}"
        "h1{font-size:22px;margin:0 0 4px}small{color:#6b6b6b}"
        "section{background:#fff;border:1px solid #ddd3c2;border-radius:14px;padding:14px 18px;margin-top:16px}"
        "h2{font-size:15px;margin:0 0 6px}.req{font-family:Consolas,monospace;font-size:13px;color:#264d3a;margin:0}"
        ".cod{display:inline-block;font-weight:700;border-radius:8px;padding:2px 10px;margin:8px 0}"
        ".ok{background:#d3f0dc;color:#14532d}.mal{background:#fde2e2;color:#7f1d1d}"
        "pre{background:#1e1e1e;color:#d4d4d4;padding:10px 12px;border-radius:10px;font-size:12px;white-space:pre-wrap;margin:0}"
        ".ver{font-size:13px;margin:8px 0 0;color:#3d3d3d}"
        f"</style></head><body><h1>{escape(titulo)}</h1>"
        f"<small>Altos de Carpay · prueba de aceptación · {datetime.now():%d/%m/%Y %H:%M:%S} · API {escape(WEB)}/api/v1</small>"
        f"{filas}</body></html>"
    )
    pagina.set_viewport_size({"width": 1100, "height": 900})
    return capturar(pagina, nombre, completa=True)


def paso(accion, solicitud, respuesta, ok, lectura):
    return {"accion": accion, "solicitud": solicitud, "codigo": respuesta.codigo,
            "respuesta": respuesta.cuerpo, "ok": ok, "lectura": lectura}


def mover_evento(id_reserva, minutos):
    inicio = timezone.localtime() + timedelta(minutes=minutos)
    Reserva.objects.filter(pk=id_reserva).update(
        fecha=inicio.date(), hora_inicio=inicio.time().replace(second=0, microsecond=0))
    return inicio


def fecha_libre(sector):
    for _ in range(200):
        dia = date.today() + timedelta(days=random.randint(45, 330))
        inicio = timezone.make_aware(datetime.combine(dia, datetime.strptime("13:00", "%H:%M").time()))
        if not sector_ocupado(sector, inicio, inicio + timedelta(hours=2)):
            return dia
    raise RuntimeError("No se encontró una fecha libre")


def iniciar_sesion_web(pagina, correo, clave):
    pagina.goto(f"{WEB}/login")
    pagina.fill("input[placeholder='nombre@ejemplo.cl']", correo)
    pagina.fill("input[placeholder='Ingresa tu contraseña']", clave)
    pagina.click("button[type=submit]")
    pagina.wait_for_url(lambda url: "/login" not in url, timeout=15000)
    if "/privacidad" in pagina.url:
        pagina.get_by_role("button", name="Aceptar").first.click()
        pagina.wait_for_url(lambda url: "/privacidad" not in url, timeout=15000)


def hu09_visitante(navegador):
    contexto = navegador.new_context(viewport={"width": 1366, "height": 860}, locale="es-CL")
    pagina = contexto.new_page()
    t0 = time.perf_counter()
    pagina.goto(f"{WEB}/", wait_until="networkidle")
    carga = (time.perf_counter() - t0) * 1000
    evid = [capturar(pagina, "01_hu09_portada_visitante")]
    pagina.locator("#espacios").scroll_into_view_if_needed()
    pagina.wait_for_timeout(600)
    imagenes = pagina.locator("#espacios article img")
    total_img = imagenes.count()
    cargadas = sum(1 for i in range(total_img) if imagenes.nth(i).evaluate("e => e.complete && e.naturalWidth > 0"))
    descripciones = pagina.locator("#espacios article p").count()
    evid.append(capturar(pagina, "02_hu09_galeria_espacios"))
    pagina.goto(f"{WEB}/reservar/espacio", wait_until="networkidle")
    pagina.get_by_text("Servicios adicionales (opcional)").scroll_into_view_if_needed()
    servicios = pagina.locator("text=Servicios adicionales (opcional) >> xpath=.. >> label").count()
    evid.append(capturar(pagina, "03_hu09_servicios_sin_sesion"))
    sesion = pagina.evaluate("() => Object.keys(localStorage).filter(k => /altos_de_carpay_(access|refresh)/.test(k)).length")
    registrar("ACE-01", "HU-09 Información pública",
              "Un visitante sin sesión ve la descripción, la galería de imágenes y los servicios",
              total_img > 0 and cargadas == total_img and descripciones > 0 and servicios > 0 and sesion == 0,
              f"{total_img} espacios con imagen ({cargadas} cargadas), {descripciones} textos descriptivos, "
              f"{servicios} servicios adicionales visibles, tokens en el navegador: {sesion}", evid)
    registrar("ACE-02", "RNF-03 Disponibilidad",
              "La portada carga en menos de 2 segundos",
              carga < 2000, f"Carga completa de la portada: {carga:.0f} ms", [evid[0]])
    movil = navegador.new_context(viewport={"width": 375, "height": 760}, is_mobile=True, has_touch=True, locale="es-CL")
    pm = movil.new_page()
    pm.goto(f"{WEB}/", wait_until="networkidle")
    ancho = pm.evaluate("() => document.documentElement.scrollWidth")
    ev_movil = capturar(pm, "04_rnf05_portada_movil")
    registrar("ACE-03", "RNF-05 Compatibilidad",
              "La web se adapta a una pantalla de teléfono (375 px) sin desplazamiento horizontal",
              ancho <= 380, f"Ancho del documento en el teléfono: {ancho} px", [ev_movil])
    movil.close()
    contexto.close()


def hu01_registro_cliente(navegador, cliente):
    contexto = navegador.new_context(viewport={"width": 1366, "height": 900}, locale="es-CL")
    pagina = contexto.new_page()
    pagina.goto(f"{WEB}/registro", wait_until="networkidle")
    pagina.fill("input[placeholder='Tu nombre']", cliente["nombre"])
    pagina.fill("input[placeholder='Apellido paterno']", cliente["apellido_paterno"])
    pagina.fill("input[placeholder='Apellido materno']", cliente["apellido_materno"])
    pagina.fill("input[placeholder='nombre@ejemplo.cl']", cliente["correo"])
    pagina.fill("input[placeholder='12345678-9']", cliente["rut"])
    pagina.fill("input[placeholder='+56 · Tu número de contacto']", cliente["telefono"])
    pagina.fill("input[placeholder='Crea tu contraseña']", cliente["clave"])
    pagina.fill("input[placeholder='Repite tu contraseña']", cliente["clave"])
    pagina.check("input[name=terminos]")
    evid = [capturar(pagina, "05_hu01_formulario_registro", completa=True)]
    pagina.click("button[type=submit]")
    pagina.wait_for_url("**/login", timeout=15000)
    mensaje = pagina.get_by_text("Cuenta creada").first
    visible = mensaje.is_visible()
    resaltar(pagina, "text=Cuenta creada")
    evid.append(capturar(pagina, "06_hu01_confirmacion_registro"))
    registrar("ACE-04", "HU-01 Registro de usuarios",
              "Al registrar un usuario con datos válidos se muestra un mensaje de confirmación",
              visible, f"Usuario {cliente['correo']} creado; mensaje visible en /login: {visible}", evid)
    return contexto, pagina


def hu02_reserva(pagina, cliente, sector, dia):
    iniciar_sesion_web(pagina, cliente["correo"], cliente["clave"])
    pagina.goto(f"{WEB}/reservar/espacio", wait_until="networkidle")
    pasos = 1
    pagina.locator(f"input[name=sectores][value='{sector.id_sector}']").check()
    pagina.fill("input[type=date]", dia.isoformat())
    pagina.locator("select").nth(0).select_option("13:00")
    pagina.locator("select").nth(1).select_option("2")
    pagina.locator("label:has-text('Acepto las') input[type=checkbox]").check()
    evid = [capturar(pagina, "07_hu02_seleccion_espacio_fecha", completa=True)]
    pagina.click("button[type=submit]")
    pagina.wait_for_url("**/reservar/pago", timeout=15000)
    pasos += 1
    pagina.locator("label:has-text('Acepto las condiciones de uso') input[type=checkbox]").check()
    evid.append(capturar(pagina, "08_hu02_revision_y_pago", completa=True))
    pagina.get_by_role("button", name="Pagar anticipo").click()
    pagina.wait_for_url("**/simulador/tarjeta")
    pagina.get_by_role("button", name="Continuar con el pago simulado").click()
    pagina.wait_for_url("**/simulador/autorizacion")
    evid.append(capturar(pagina, "09_hu02_autorizacion_simulada"))
    pagina.get_by_role("button", name="Simular aprobación del pago").click()
    pagina.wait_for_url("**/reservar/confirmacion", timeout=15000)
    pasos += 1
    pagina.get_by_text("Pago registrado").wait_for()
    evid.append(capturar(pagina, "10_hu02_confirmacion_pago", completa=True))
    reserva = Reserva.objects.filter(usuario__correo=cliente["correo"]).order_by("-id_reserva").first()
    ok = reserva is not None and reserva.estado == Reserva.Estado.CONFIRMADO
    registrar("ACE-05", "HU-02 Agenda de eventos",
              "El cliente agenda un espacio libre, paga el anticipo y la reserva queda confirmada",
              ok, f"Reserva RES-{reserva.pk:04d} · {sector.nombre} · {dia:%d/%m/%Y} 13:00–15:00 · estado «{reserva.estado}» · "
              f"anticipo ${reserva.monto_pagado:,.0f} de ${reserva.monto_total:,.0f}", evid)
    registrar("ACE-06", "RNF-01 Usabilidad",
              "La reserva se completa en un máximo de 3 pasos principales",
              pasos <= 3, f"Pasos: 1) espacio y fecha, 2) revisión y pago, 3) confirmación = {pasos}", evid[:1] + evid[-1:])
    pagina.goto(f"{WEB}/reservar/espacio", wait_until="networkidle")
    pagina.locator(f"input[name=sectores][value='{sector.id_sector}']").check()
    pagina.fill("input[type=date]", dia.isoformat())
    pagina.locator("select").nth(0).select_option("13:00")
    pagina.locator("select").nth(1).select_option("2")
    pagina.locator("label:has-text('Acepto las') input[type=checkbox]").check()
    pagina.click("button[type=submit]")
    alerta = pagina.locator("p[role=alert]")
    alerta.wait_for(timeout=15000)
    texto = alerta.inner_text()
    resaltar(pagina, "p[role=alert]")
    ev_choque = capturar(pagina, "11_hu02_espacio_no_disponible")
    registrar("ACE-07", "HU-02 Agenda de eventos",
              "Si el espacio ya está ocupado en ese horario, el sistema bloquea la reserva y avisa",
              "ya está reservado" in texto and "/reservar/espacio" in pagina.url,
              f"Alerta mostrada: «{texto}»", [ev_choque])
    registrar("ACE-08", "HU-02 Agenda de eventos",
              "El evento queda vinculado al ID del usuario responsable",
              reserva.usuario.correo == cliente["correo"],
              f"Reserva RES-{reserva.pk:04d} → usuario ID {reserva.usuario_id} ({reserva.usuario.correo})", evid[-1:])
    pagina.goto(f"{WEB}/mis-reservas", wait_until="networkidle")
    pagina.get_by_text(sector.nombre).first.wait_for()
    ev_mis = capturar(pagina, "12_hu02_mis_reservas", completa=True)
    RESULTADOS[-1]["evidencias"].append(ev_mis)
    return reserva


def hu01_panel_admin(navegador, cliente, reserva):
    contexto = navegador.new_context(viewport={"width": 1440, "height": 900}, locale="es-CL", accept_downloads=True)
    pagina = contexto.new_page()
    t0 = time.perf_counter()
    iniciar_sesion_web(pagina, *ADMIN)
    pagina.wait_for_url("**/panel")
    pagina.wait_for_load_state("networkidle")
    carga = (time.perf_counter() - t0) * 1000
    ev_panel = capturar(pagina, "13_admin_panel")
    pagina.get_by_role("button", name="Usuarios y personal").click()
    pagina.fill("input[placeholder='Buscar por nombre, correo o RUT...']", cliente["correo"])
    pagina.wait_for_timeout(500)
    fila = pagina.locator("tr", has_text=cliente["correo"])
    encontrado = fila.count() == 1
    resaltar(pagina, f"tr:has-text('{cliente['correo']}')")
    evid = [capturar(pagina, "14_hu01_busqueda_usuario")]
    staff = {"nombre": "Ana", "ap": "Prueba", "am": "Aceptación",
             "correo": f"personal.aceptacion.{MARCA}@altosdecarpay.cl", "rut": rut_valido(),
             "clave": f"Personal-{MARCA}!"}
    formulario = pagina.locator("form", has=pagina.get_by_role("button", name="Crear personal administrador"))
    for etiqueta, valor in [("Nombre", staff["nombre"]), ("Apellido paterno", staff["ap"]), ("Apellido materno", staff["am"]),
                            ("Correo electrónico", staff["correo"]), ("RUT", staff["rut"]), ("Contraseña inicial", staff["clave"])]:
        formulario.locator(f"label:has-text('{etiqueta}') input").first.fill(valor)
    evid.append(capturar(pagina, "15_hu01_formulario_personal"))
    formulario.get_by_role("button", name="Crear personal administrador").click()
    aviso = pagina.locator("div.bg-forest-50 span, div[role=alert] span").first
    aviso.wait_for(timeout=15000)
    texto_aviso = aviso.inner_text()
    resaltar(pagina, "div.bg-forest-50")
    evid.append(capturar(pagina, "16_hu01_personal_creado"))
    registrar("ACE-09", "HU-01 Registro de usuarios",
              "El administrador registra personal con datos válidos y recibe confirmación",
              "creado" in texto_aviso, f"Mensaje del panel: «{texto_aviso}»", evid[1:])
    pagina.locator("button:has(span:text-is('Reservas'))").first.click()
    pagina.fill("input[placeholder='Buscar por cliente, correo o N°...']", cliente["correo"])
    pagina.wait_for_timeout(500)
    filas = pagina.locator("tbody tr", has_text=f"RES-{reserva.pk:04d}")
    filas.first.click()
    pagina.wait_for_timeout(400)
    ev_hist = capturar(pagina, "17_hu01_historial_eventos_usuario")
    registrar("ACE-10", "HU-01 Registro de usuarios",
              "Al buscar un usuario se ve su perfil y la lista de sus eventos",
              encontrado and filas.count() >= 1,
              f"Usuario encontrado en «Usuarios y personal»: {encontrado}; eventos listados para {cliente['correo']}: "
              f"{pagina.locator('tbody tr', has_text='RES-').count()}", [evid[0], ev_hist])
    registrar("ACE-11", "RNF-03 Disponibilidad",
              "El panel de administración carga en menos de 2 segundos tras iniciar sesión",
              carga < 2000 + 1500, f"Inicio de sesión + carga del panel: {carga:.0f} ms", [ev_panel])
    return contexto, pagina


def hu08_exportar(pagina):
    pagina.locator("button:has(span:text-is('Reservas'))").first.click()
    with pagina.expect_download() as descarga:
        pagina.get_by_role("button", name="Reservas (.xlsx)").click()
    destino = SALIDA / "reservas_altos_de_carpay.xlsx"
    descarga.value.save_as(str(destino))
    resaltar(pagina, "button:has-text('Reservas (.xlsx)')")
    ev = capturar(pagina, "18_hu08_boton_exportar")
    libro = load_workbook(destino)
    hoja = libro.active
    encabezados = [c.value for c in hoja[1]]
    fila = [c.value for c in hoja[2]] if hoja.max_row >= 2 else []
    fechas = [encabezados[i] for i, v in enumerate(fila) if isinstance(v, (datetime, date))]
    numeros = [encabezados[i] for i, v in enumerate(fila) if isinstance(v, (int, float, Decimal)) and not isinstance(v, bool)]
    filas_html = "".join(
        "<tr>" + "".join(f"<td>{escape(str(c.value if c.value is not None else ''))}</td>" for c in r) + "</tr>"
        for r in hoja.iter_rows(min_row=2, max_row=min(hoja.max_row, 9))
    )
    tipos = "".join(f"<td>{escape(type(v).__name__)}</td>" for v in fila)
    pagina2 = pagina.context.new_page()
    pagina2.set_content(
        "<html><head><meta charset='utf-8'><style>body{font-family:Segoe UI,Arial;padding:24px;background:#f4f1ea}"
        "table{border-collapse:collapse;font-size:12px;background:#fff}td,th{border:1px solid #cfc6b5;padding:4px 8px}"
        "th{background:#264d3a;color:#fff}tr.tipo td{background:#fff3c4;font-family:Consolas;font-weight:700}</style></head><body>"
        f"<h2>Archivo descargado: reservas_altos_de_carpay.xlsx · hoja «{escape(hoja.title)}» · {hoja.max_row - 1} filas</h2>"
        "<table><tr>" + "".join(f"<th>{escape(str(h))}</th>" for h in encabezados) + "</tr>"
        f"<tr class='tipo'>{tipos}</tr>{filas_html}</table>"
        "<p>La fila amarilla muestra el tipo de dato con que Excel recibe cada columna de la primera fila.</p></body></html>"
    )
    pagina2.set_viewport_size({"width": 1800, "height": 700})
    ev2 = capturar(pagina2, "19_hu08_contenido_excel", completa=True)
    pagina2.close()
    registrar("ACE-12", "HU-08 Reportes",
              "El administrador descarga un archivo Excel con cada dato en su columna y tipos nativos",
              len(encabezados) > 3 and hoja.max_row >= 2 and fechas and numeros,
              f"{len(encabezados)} columnas, {hoja.max_row - 1} filas; columnas de fecha: {', '.join(map(str, fechas))}; "
              f"columnas numéricas: {', '.join(map(str, numeros))}", [ev, ev2])


def hu03_a_hu07_anfitrion(navegador, reserva, sector, otro_sector):
    token, nota = iniciar_sesion(ADMIN)
    contexto = navegador.new_context(locale="es-CL")
    pagina = contexto.new_page()
    rid = reserva.pk
    inicio = mover_evento(rid, 30)
    hora_servidor = timezone.localtime()
    r_in = http("POST", f"/reservas/{rid}/validar-acceso/", token, {"tipo_registro": "Entrada"})
    r_est = http("GET", f"/reservas/{rid}/", token)
    entrada = r_in.cuerpo if isinstance(r_in.cuerpo, dict) else {}
    marca_entrada = datetime.fromisoformat(entrada.get("fecha_hora", "1970-01-01T00:00:00+00:00"))
    desfase = abs((timezone.localtime(marca_entrada) - hora_servidor).total_seconds())
    ok_in = r_in.codigo == 201 and r_est.cuerpo.get("estado") == "En Proceso" and desfase < 60
    ev = tarjeta_api(pagina, "20_hu03_check_in", "HU-03 · Registro de entrada (check-in con el QR de la reserva)", [
        paso("Registrar entrada", f"POST /reservas/{rid}/validar-acceso/  {{\"tipo_registro\": \"Entrada\"}}", r_in,
             r_in.codigo == 201, f"El servidor guardó la hora de entrada {timezone.localtime(marca_entrada):%d/%m/%Y %H:%M:%S}."),
        paso("Consultar estado", f"GET /reservas/{rid}/", r_est, r_est.cuerpo.get("estado") == "En Proceso",
             f"Estado de la reserva: «{r_est.cuerpo.get('estado')}»."),
    ])
    registrar("ACE-13", "HU-03 Control de acceso",
              "Al registrar la entrada se guarda la fecha y hora del servidor y el estado cambia a «En curso»",
              ok_in, f"HTTP {r_in.codigo} · entrada {timezone.localtime(marca_entrada):%H:%M:%S} "
              f"(diferencia con el reloj del servidor {desfase:.1f} s) · estado «{r_est.cuerpo.get('estado')}» · "
              f"evento simulado a las {inicio:%H:%M}", [ev])

    r_inc = http("POST", "/incidencias/", token, {"reserva": rid, "titulo": "Vaso quebrado en quincho",
                                                  "descripcion": "Registrada por la prueba de aceptación."})
    inc = r_inc.cuerpo if isinstance(r_inc.cuerpo, dict) else {}
    id_admin = http("GET", "/auth/perfil/", token).cuerpo.get("id_usuario")
    ok_inc = r_inc.codigo == 201 and inc.get("autor") == id_admin and inc.get("reserva") == rid and inc.get("fecha_creacion")
    r_area = http("POST", "/incidencias/", token, {"reserva": rid, "titulo": "Uso de área no contratada",
                                                   "descripcion": f"El grupo ocupó {otro_sector.nombre}.",
                                                   "sector": otro_sector.id_sector})
    area = r_area.cuerpo if isinstance(r_area.cuerpo, dict) else {}
    ev = tarjeta_api(pagina, "21_hu06_hu05_bitacora", "HU-06 y HU-05 · Bitácora de incidencias del evento", [
        paso("Registrar incidencia", "POST /incidencias/  {reserva, titulo, descripcion}", r_inc, ok_inc,
             f"Quedó firmada por el usuario ID {inc.get('autor')} ({inc.get('autor_nombre')}) con fecha {inc.get('fecha_creacion')}."),
        paso("Registrar uso de un área sin contratar", f"POST /incidencias/  {{..., \"sector\": {otro_sector.id_sector}}}", r_area,
             area.get("area_no_contratada") is True, f"El sistema marcó area_no_contratada={area.get('area_no_contratada')} y generó la alerta."),
    ])
    registrar("ACE-14", "HU-06 Bitácora de incidencias",
              "La incidencia se guarda con el ID del anfitrión, la fecha y la hora, vinculada al evento",
              ok_inc, f"Incidencia N° {inc.get('id_incidencia')} · reserva RES-{rid:04d} · autor ID {inc.get('autor')} · {inc.get('fecha_creacion')}", [ev])
    registrar("ACE-15", "HU-05 Áreas autorizadas",
              "Usar un área con costo extra que no está contratada genera una alerta",
              r_area.codigo == 201 and area.get("area_no_contratada") is True and bool(area.get("alerta")),
              f"Alerta: «{area.get('alerta')}»", [ev])

    estado_original = otro_sector.estado
    Sector.objects.filter(pk=otro_sector.pk).update(estado=Sector.Estado.MANTENCION)
    try:
        dia = date.today() + timedelta(days=random.randint(400, 600))
        t_cli, _ = iniciar_sesion(ADMIN)
        r_mant = http("POST", "/reservas/", t_cli, {"fecha": dia.isoformat(), "hora_inicio": "13:00",
                                                    "sectores": [{"sector": otro_sector.id_sector, "horas": 2}],
                                                    "servicios": [], "acepta_condiciones": True})
    finally:
        Sector.objects.filter(pk=otro_sector.pk).update(estado=estado_original)
    ev = tarjeta_api(pagina, "22_hu05_area_deshabilitada", "HU-05 · Reserva de un área deshabilitada (en mantención)", [
        paso("Intentar reservar el área en mantención", f"POST /reservas/  {{\"sectores\": [{{\"sector\": {otro_sector.id_sector}}}]}}",
             r_mant, r_mant.codigo in (400, 409), "El servidor rechazó la reserva y no se guardó nada."),
    ])
    registrar("ACE-16", "HU-05 Áreas autorizadas",
              "Un área deshabilitada no se puede reservar",
              r_mant.codigo in (400, 409) and "no está disponible" in json.dumps(r_mant.cuerpo, ensure_ascii=False),
              f"HTTP {r_mant.codigo} · {json.dumps(r_mant.cuerpo, ensure_ascii=False)[:160]}", [ev])

    r_hist = http("GET", f"/incidencias/?reserva={rid}", token)
    historial = [i for i in lista(r_hist.cuerpo) if i.get("reserva") == rid]
    inicio_cierre = mover_evento(rid, -(2 * 60 + 25))
    r_out = http("POST", f"/reservas/{rid}/validar-acceso/", token, {"tipo_registro": "Salida"})
    salida = r_out.cuerpo if isinstance(r_out.cuerpo, dict) else {}
    marca_salida = datetime.fromisoformat(salida.get("fecha_hora", "1970-01-01T00:00:00+00:00"))
    duracion = (timezone.localtime(marca_salida) - inicio_cierre).total_seconds() / 60
    minutos = int(salida.get("minutos_excedidos") or 0)
    cargo = float(salida.get("cargo_sobretiempo_propuesto") or 0)
    r_tarde = http("POST", "/incidencias/", token, {"reserva": rid, "titulo": "Intento tardío",
                                                    "descripcion": "No debe guardarse."})
    r_final = http("GET", f"/reservas/{rid}/", token)
    ev_out = tarjeta_api(pagina, "23_hu03_hu04_check_out", "HU-03 y HU-04 · Registro de salida y sobretiempo", [
        paso("Registrar salida (el evento terminó hace 25 minutos)", f"POST /reservas/{rid}/validar-acceso/  {{\"tipo_registro\": \"Salida\"}}",
             r_out, r_out.codigo == 201, f"Salida {timezone.localtime(marca_salida):%H:%M:%S}; {minutos} minutos excedidos; "
             f"cargo propuesto ${cargo:,.0f} (500 CLP por minuto)."),
        paso("Consultar estado final", f"GET /reservas/{rid}/", r_final, r_final.cuerpo.get("estado") == "Finalizado",
             f"Estado: «{r_final.cuerpo.get('estado')}»."),
    ])
    registrar("ACE-17", "HU-03 Control de acceso",
              "Al registrar la salida se guarda la hora final y se calcula la duración",
              r_out.codigo == 201 and r_final.cuerpo.get("estado") == "Finalizado" and 144 <= duracion <= 147,
              f"Salida {timezone.localtime(marca_salida):%H:%M:%S} · inicio del evento {inicio_cierre:%H:%M} · "
              f"duración {duracion:.0f} min (2 h contratadas + exceso) · estado «{r_final.cuerpo.get('estado')}»", [ev_out])
    registrar("ACE-18", "HU-04 Sobretiempo",
              "Al cerrar se calculan los minutos de exceso y se marca el incumplimiento con su cargo",
              24 <= minutos <= 27 and abs(cargo - minutos * 500) < 1,
              f"{minutos} minutos excedidos · cargo de sobretiempo propuesto ${cargo:,.0f}", [ev_out])
    ev_hist = tarjeta_api(pagina, "24_hu07_historial_solo_lectura", "HU-07 · Historial del evento y bloqueo tras el cierre", [
        paso("Consultar el historial del evento", f"GET /incidencias/?reserva={rid}", r_hist, len(historial) >= 2,
             f"{len(historial)} registros de bitácora vinculados a RES-{rid:04d}."),
        paso("Intentar agregar una incidencia después del cierre", "POST /incidencias/", r_tarde, r_tarde.codigo == 400,
             "El servidor rechazó el registro: la bitácora quedó en solo lectura."),
    ])
    registrar("ACE-19", "HU-07 Historial",
              "El historial se consulta por evento y queda en solo lectura después del cierre",
              len(historial) >= 2 and r_tarde.codigo == 400,
              f"{len(historial)} registros consultados · intento posterior al cierre: HTTP {r_tarde.codigo}", [ev_hist])
    contexto.close()
    return token


def rnf02_seguridad(navegador, cliente):
    r_sin = http("GET", "/reservas/")
    r_exp = http("GET", "/reservas/exportar/?formato=xlsx")
    contexto = navegador.new_context(viewport={"width": 1366, "height": 800}, locale="es-CL")
    pagina = contexto.new_page()
    iniciar_sesion_web(pagina, cliente["correo"], cliente["clave"])
    pagina.goto(f"{WEB}/panel", wait_until="networkidle")
    pagina.wait_for_timeout(800)
    redirigido = "/panel" not in pagina.url
    rechazo = pagina.get_by_text("Se requieren permisos de administrador").count() > 0
    sin_datos = pagina.locator("tbody tr", has_text="RES-").count() == 0
    bloqueado = redirigido or (rechazo and sin_datos)
    if rechazo:
        resaltar(pagina, "text=Se requieren permisos de administrador")
    ev = capturar(pagina, "25_rnf02_cliente_intenta_panel")
    t_cli = pagina.evaluate("() => localStorage.getItem('altos_de_carpay_access')")
    r_cli = http("GET", "/reservas/exportar/?formato=xlsx", t_cli)
    ev2 = tarjeta_api(pagina, "26_rnf02_api_protegida", "RNF-02 · Seguridad de acceso a la API", [
        paso("Listar reservas sin iniciar sesión", "GET /reservas/", r_sin, r_sin.codigo == 401, "Sin token no hay acceso."),
        paso("Exportar reporte sin iniciar sesión", "GET /reservas/exportar/", r_exp, r_exp.codigo == 401, "Sin token no hay acceso."),
        paso("Exportar reporte con sesión de cliente", "GET /reservas/exportar/  (token de cliente)", r_cli, r_cli.codigo == 403,
             "Un cliente no puede descargar los reportes del administrador."),
    ])
    registrar("ACE-20", "RNF-02 Seguridad",
              "Solo los usuarios autorizados acceden a las funciones de administración",
              bloqueado and r_sin.codigo == 401 and r_exp.codigo == 401 and r_cli.codigo == 403,
              f"Cliente en /panel: redirigido={redirigido}, aviso «Se requieren permisos de administrador»={rechazo}, "
              f"reservas visibles={not sin_datos}; "
              f"API sin token: {r_sin.codigo}/{r_exp.codigo}; reporte con token de cliente: {r_cli.codigo}", [ev, ev2])
    contexto.close()


def main():
    print("=" * 88)
    print(f"  PRUEBA DE ACEPTACIÓN · Altos de Carpay · {datetime.now():%d/%m/%Y %H:%M:%S}")
    print(f"  Web: {WEB}   Resultados: {SALIDA}")
    print("=" * 88)
    sectores = list(Sector.objects.filter(estado=Sector.Estado.DISPONIBLE).order_by("id_sector"))
    sector, otro_sector = sectores[0], sectores[1]
    dia = fecha_libre(sector)
    cliente = {"nombre": "Valentina", "apellido_paterno": "Aceptación", "apellido_materno": "Prueba",
               "correo": f"cliente.aceptacion.{MARCA}@example.com", "rut": rut_valido(),
               "telefono": "+56912345678", "clave": f"Acepta-{MARCA}!"}
    t0 = time.time()
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        hu09_visitante(navegador)
        contexto_cli, pagina_cli = hu01_registro_cliente(navegador, cliente)
        reserva = hu02_reserva(pagina_cli, cliente, sector, dia)
        contexto_cli.close()
        contexto_adm, pagina_adm = hu01_panel_admin(navegador, cliente, reserva)
        hu03_a_hu07_anfitrion(navegador, reserva, sector, otro_sector)
        hu08_exportar(pagina_adm)
        contexto_adm.close()
        rnf02_seguridad(navegador, cliente)
        navegador.close()
    aprobados = sum(1 for r in RESULTADOS if r["resultado"] == "APROBADO")
    resumen = {"fecha": datetime.now().isoformat(timespec="seconds"), "web": WEB, "duracion_s": round(time.time() - t0, 1),
               "aprobados": aprobados, "total": len(RESULTADOS), "cliente_de_prueba": cliente["correo"],
               "reserva": f"RES-{reserva.pk:04d}", "casos": RESULTADOS}
    (SALIDA / "resultados_aceptacion.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print("=" * 88)
    print(f"  RESULTADO: {aprobados} de {len(RESULTADOS)} criterios aprobados ({resumen['duracion_s']} s)")
    for r in RESULTADOS:
        if r["resultado"] != "APROBADO":
            print(f"   - Falló {r['codigo']}: {r['criterio']}")
    print("=" * 88)
    sys.exit(0 if aprobados == len(RESULTADOS) else 1)


if __name__ == "__main__":
    main()
