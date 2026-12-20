"""Datos de ejemplo: productos, ventas y gastos inventados para ver el panel andando antes de conectar la tienda.

Todo lo que se carga acá queda marcado con ejemplo = 1, así se saca de una sola vez desde Conexión
(y se saca solo al conectar la tienda de verdad). Los productos de ejemplo no tienen variante de
Tiendanube, así que nunca se manda nada a la tienda.
"""
from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone

try:
    from .base import Base, ahora_ms
except ImportError:  # pragma: no cover
    from base import Base, ahora_ms

AR = timezone(timedelta(hours=-3))
DIA = 86_400_000
MIN = 60_000
RENOVAR_MS = 12 * 3_600_000  # si los datos tienen más de 12 horas, al prender la app se vuelven a armar (para que "hoy" tenga ventas)

# nombre, sku, precio, costo, stock al final, mínimo
PRODUCTOS = [
    ('Ventilador de pie 18"', "VENT-18", 45900, 27000, 14, 4), ("Ventilador de mano recargable", "VENT-MANO", 6900, 2900, 38, 10),
    ("Turbo ventilador de mesa", "VENT-TURBO", 32500, 19800, 6, 3), ("Casco rebatible negro mate", "CASCO-REB", 68000, 41000, 5, 2),
    ("Soporte de celular para moto", "MOTO-SOP", 9800, 3900, 25, 6), ("Cubre puños térmicos", "MOTO-PUÑO", 14500, 7200, 11, 4),
    ("Funda silicona iPhone 13", "FUN-IP13", 5900, 1600, 42, 10), ("Funda antigolpe Samsung A54", "FUN-A54", 6500, 1900, 3, 8),
    ("Cargador rápido 20W", "CARG-20W", 11900, 5200, 30, 8), ("Auriculares inalámbricos", "AURI-BT", 18900, 8700, 17, 5),
    ("Lámpara LED de escritorio", "LAMP-LED", 15800, 7400, 9, 3), ("Organizador de cocina giratorio", "COC-GIRA", 12400, 5100, 0, 3),
    ("Set de 6 contenedores herméticos", "COC-HERM", 16900, 7800, 21, 5), ("Tira LED RGB 5 m", "LED-RGB5", 13500, 5600, 19, 5),
    ("Mini aspiradora para auto", "AUTO-ASP", 21900, 10900, 8, 3), ("Sticker reflectivo", "STK-REF", 1500, 0, 0, 0),
]
CLIENTES = [
    ("Ana Gómez", "2615551234", "Mendoza", "ana.gomez"), ("Juan Pérez", "2614449876", "Godoy Cruz", "juanpe"),
    ("Lucía Funes", "2616667788", "Luján de Cuyo", "lufunes"), ("Martín Sosa", "2615123344", "Guaymallén", "msosa"),
    ("Carla Ríos", "2614012233", "Las Heras", "carla.rios"), ("Diego Ortiz", "2616334455", "Maipú", "dortiz"),
    ("Sofía Navarro", "2615778899", "Mendoza", "sofinavarro"), ("Pablo Aguirre", "2617001122", "San Rafael", "paguirre"),
    ("Valentina Díaz", "2614556677", "Godoy Cruz", "vale.diaz"), ("Nicolás Molina", "2616998877", "Guaymallén", "nicomolina"),
]
CALLES = ["San Martín", "Belgrano", "Las Heras", "Colón", "Godoy Cruz", "Perú", "Paso de los Andes"]


def hay(base: Base) -> dict:
    """Cuántos datos de ejemplo hay cargados."""
    return {t: base.uno(f"SELECT COUNT(*) n FROM {t} WHERE ejemplo = 1")["n"] for t in ("productos", "ventas", "plata")}


def _armar_venta(r: random.Random, ts: int, origen: str, prods: list[dict], numero: int, ahora: int) -> dict:
    """Arma una venta (sin guardarla). prods: productos con 'id' (o índice), nombre, sku, precio y costo."""
    items = []
    for _ in range(1 if r.random() < .7 else 2):
        p = r.choice(prods)
        if any(i["producto_id"] == p["id"] for i in items):
            continue
        items.append({"producto_id": p["id"], "nombre": p["nombre"], "sku": p["sku"], "cantidad": 1 if r.random() < .85 else 2,
                      "precio": p["precio"], "costo": p["costo"], "sin_producto": False, "variante": "", "imagen": ""})
    subtotal = sum(i["precio"] * i["cantidad"] for i in items)
    costo = round(sum(i["costo"] * i["cantidad"] for i in items), 2)
    nombre, tel, ciudad, mail = r.choice(CLIENTES)
    if origen == "web":
        envio = 0 if r.random() < .45 else 3500
        enviado = ts < ahora - 3 * DIA
        det = {
            "creado_ts": ts - 6 * MIN, "pagado_ts": ts, "enviado_ts": ts + DIA if enviado else None, "cancelado_ts": None,
            "estado": "open", "estado_pago": "paid",
            "estado_envio": ("delivered" if ts < ahora - 6 * DIA else "shipped") if enviado else "unpacked",
            "origen": "store", "moneda": "ARS",
            "envio": {"metodo": "Envío a domicilio (48 hs)" if envio else "Retiro en el local", "transportista": "", "retiro": not envio,
                      "cobrado": envio, "costo_tienda": 3200 if envio else 0, "seguimiento": "", "seguimiento_url": "",
                      "destinatario": nombre, "telefono": tel,
                      "direccion": f"{r.choice(CALLES)} {100 + r.randrange(2400)}" if envio else "", "localidad": "",
                      "ciudad": ciudad if envio else "", "provincia": "Mendoza" if envio else "", "cp": "5500" if envio else ""},
            "pago": {"plataforma": "Mercado Pago", "metodo": r.choice(["credit_card", "credit_card", "debit_card", "account_money"]),
                     "tarjeta": r.choice(["visa", "mastercard", "naranja"]), "cuotas": r.choice([1, 1, 3, 3, 6]),
                     "operacion": str(90_000_000_000 + r.randrange(9_000_000_000))},
            "descuentos": {"total": 0, "cupon": 0, "medio_pago": 0, "cupones": []},
            "facturacion": {"nombre": nombre, "documento": "", "direccion": "", "ciudad": "", "provincia": "", "cp": ""},
            "nota_cliente": "", "nota_tienda": "",
        }
        return {"ts": ts, "origen": "web", "pedido_numero": str(numero), "items": items, "subtotal": subtotal, "envio": envio,
                "descuento": 0, "total": subtotal + envio, "costo": costo, "medio_pago": "Mercado Pago",
                "cliente": {"nombre": nombre, "email": mail + "@ejemplo.com", "telefono": tel, "documento": "", "ciudad": ciudad,
                            "provincia": "Mendoza"},
                "detalle": det, "envio_costo": det["envio"]["costo_tienda"]}
    con_cliente, descuento = r.random() < .6, 1000 if r.random() < .2 else 0
    return {"ts": ts, "origen": "mostrador", "pedido_numero": "", "items": items, "subtotal": subtotal, "envio": 0,
            "descuento": descuento, "total": max(subtotal - descuento, 0), "costo": costo,
            "medio_pago": r.choice(["Efectivo", "Transferencia", "Transferencia", "Mercado Pago"]),
            "cliente": {"nombre": nombre, "telefono": tel, "email": ""} if con_cliente else {"nombre": "", "telefono": "", "email": ""},
            "detalle": {"nota_tienda": r.choice(["", "", "Pidió por WhatsApp", "Retiró en mano"])}, "envio_costo": 0}


def _guardar_venta(base: Base, v: dict, saldos: dict) -> int:
    """Guarda la venta y descuenta el stock con su línea en el kardex (sin avisar a Tiendanube)."""
    cur = base.con.execute(
        "INSERT INTO ventas (ts, origen, pedido_numero, items, subtotal, envio, descuento, total, costo, medio_pago, cliente, "
        "detalle, envio_costo, ejemplo) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,1)",
        (v["ts"], v["origen"], v["pedido_numero"], json.dumps(v["items"]), v["subtotal"], v["envio"], v["descuento"], v["total"],
         v["costo"], v["medio_pago"], json.dumps(v["cliente"]), json.dumps(v["detalle"]), v["envio_costo"]))
    vid = cur.lastrowid
    tipo, detalle = ("Venta web", f"Pedido #{v['pedido_numero']}") if v["origen"] == "web" else ("Venta mostrador", f"Venta {vid}")
    for i in v["items"]:
        _mover(base, saldos, i["producto_id"], -i["cantidad"], tipo, detalle, v["ts"], vid)
    return vid


def _mover(base: Base, saldos: dict, pid: int, cant: float, tipo: str, detalle: str, ts: int, venta_id: int | None) -> None:
    saldos[pid] = round(saldos[pid] + cant, 3)
    base.con.execute("INSERT INTO movimientos (ts, producto_id, cantidad, saldo, tipo, detalle, venta_id) VALUES (?,?,?,?,?,?,?)",
                     (ts, pid, cant, saldos[pid], tipo, detalle, venta_id))


def cargar(base: Base, ahora: int | None = None, semilla: int = 261) -> dict:
    """Carga 16 productos, ~75 días de ventas (web y por fuera) y 3 meses de gastos, compras e inversiones."""
    ahora = ahora or ahora_ms()
    r = random.Random(semilla)
    hoy = datetime.fromtimestamp(ahora / 1000, AR)

    # 1) qué se vende y cuándo (con productos "de papel", por índice)
    papel = [{"id": k, "nombre": n, "sku": s, "precio": p, "costo": c} for k, (n, s, p, c, _, _) in enumerate(PRODUCTOS) if s != "STK-REF"]
    plan = []
    for d in range(75, -1, -1):
        dia = (hoy - timedelta(days=d)).replace(hour=9, minute=0, second=0, microsecond=0)
        cuantas = 4 if d == 0 else r.randrange(4) + (2 if d % 7 in (5, 6) else 1)
        for k in range(cuantas):
            ts = int(dia.timestamp() * 1000 + r.random() * 12 * 3_600_000)
            if ts > ahora:
                ts = ahora - (k + 1) * 47 * MIN
            plan.append((ts, "web" if r.random() < .62 else "mostrador"))
    plan.sort()
    numero, ventas = 1180, []
    for ts, origen in plan:
        if origen == "web":
            numero += 1
        ventas.append(_armar_venta(r, ts, origen, papel, numero, ahora))
    # Una venta por fuera anulada, para que se vea cómo queda.
    anulada = [v for v in ventas if v["origen"] == "mostrador"][-5]
    anulada["anulada_ts"] = anulada["ts"] + 3_600_000
    vendido: dict[int, float] = {}
    for v in ventas:
        if "anulada_ts" not in v:
            for i in v["items"]:
                vendido[i["producto_id"]] = vendido.get(i["producto_id"], 0) + i["cantidad"]

    with base.transaccion():
        # 2) productos, con el stock de arranque que hace falta para terminar en el de la tabla
        ids, saldos = {}, {}
        for k, (nombre, sku, precio, costo, stock, minimo) in enumerate(PRODUCTOS):
            controla = 0 if sku == "STK-REF" else 1
            inicial = stock + vendido.get(k, 0) if controla else 0
            cur = base.con.execute(
                "INSERT INTO productos (nombre, sku, precio, costo, stock, minimo, controla_stock, sincronizado, modificado, ejemplo) "
                "VALUES (?,?,?,?,?,?,?,1,?,1)", (nombre, sku, precio, costo, stock if controla else 0, minimo, controla, ahora))
            ids[k] = cur.lastrowid
            if controla:
                saldos[ids[k]] = 0
                _mover(base, saldos, ids[k], inicial, "Inicial", "Stock de ejemplo", ahora - 80 * DIA, None)
        # 3) ventas, en orden
        for v in ventas:
            for i in v["items"]:
                i["producto_id"] = ids[i["producto_id"]]
            vid = _guardar_venta(base, v, saldos)
            if "anulada_ts" in v:
                base.con.execute("UPDATE ventas SET anulada = 1, anulada_ts = ? WHERE id = ?", (v["anulada_ts"], vid))
                for i in v["items"]:
                    _mover(base, saldos, i["producto_id"], i["cantidad"], "Anulación", f"Anula venta {vid}", v["anulada_ts"], None)
        # 4) gastos, inversiones y compras de los últimos 3 meses
        def mes(n: int) -> int:
            y, m = hoy.year, hoy.month - n
            while m < 1:
                y, m = y - 1, m + 12
            return int(datetime(y, m, 1, 12, tzinfo=AR).timestamp() * 1000)

        def plata(ts, tipo, categoria, concepto, monto, items=()):
            base.con.execute("INSERT INTO plata (ts, tipo, categoria, concepto, monto, items, ejemplo) VALUES (?,?,?,?,?,?,1)",
                             (min(ts, ahora - 2 * 3_600_000), tipo, categoria, concepto, monto, json.dumps(list(items))))

        for n in (2, 1, 0):
            plata(mes(n) + 2 * DIA, "gasto", "Plan Tiendanube", "Plan Esencial", 27000)
            plata(mes(n) + 4 * DIA, "gasto", "Publicidad", "Campaña de Instagram", 45000 + n * 5000)
            plata(mes(n) + 9 * DIA, "gasto", "Comisión Mercado Pago", "Comisiones del mes", 38000 - n * 4000)
            plata(mes(n) + 12 * DIA, "gasto", "Embalaje", "Cajas y cinta", 9800)
        plata(mes(1) + 6 * DIA, "inversion", "Equipamiento", "Estantería para depósito", 85000)
        item = lambda k, cant, cu: {"producto_id": ids[k], "nombre": PRODUCTOS[k][0], "cantidad": cant, "costo_unitario": cu}
        plata(mes(1) + 15 * DIA, "compra", "Mercadería", "Importadora Once", 540000, [item(0, 12, 27000), item(8, 40, 5400)])
        plata(mes(0) + 3 * DIA, "compra", "Mercadería", "Proveedor fundas", 96000, [item(6, 60, 1600)])
        base.con.execute("INSERT INTO config (clave, valor) VALUES ('ejemplo', 'cargado'), ('ejemplo_ts', ?) "
                         "ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor", (str(ahora),))
    return hay(base)


def borrar(base: Base) -> dict:
    """Saca todo lo de ejemplo, incluidas las ventas que se hayan hecho a mano con productos de ejemplo."""
    antes = hay(base)
    with base.transaccion():
        de_ejemplo = "SELECT id FROM productos WHERE ejemplo = 1"
        base.con.execute(f"UPDATE ventas SET ejemplo = 1 WHERE id IN (SELECT venta_id FROM movimientos "
                         f"WHERE venta_id IS NOT NULL AND producto_id IN ({de_ejemplo}))")
        base.con.execute(f"DELETE FROM movimientos WHERE producto_id IN ({de_ejemplo}) "
                         f"OR venta_id IN (SELECT id FROM ventas WHERE ejemplo = 1)")
        base.con.execute("DELETE FROM ventas WHERE ejemplo = 1")
        base.con.execute("DELETE FROM plata WHERE ejemplo = 1")
        base.con.execute("DELETE FROM productos WHERE ejemplo = 1")
        base.con.execute("INSERT INTO config (clave, valor) VALUES ('ejemplo', 'sacado') "
                         "ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor")
    return antes


def renovar_si_hace_falta(base: Base, ahora: int | None = None) -> bool:
    """Al prender la app: si los datos de ejemplo son de otro día, se vuelven a armar con fechas de hoy."""
    ahora = ahora or ahora_ms()
    if base.get("ejemplo") != "cargado" or ahora - int(base.get("ejemplo_ts") or 0) < RENOVAR_MS:
        return False
    borrar(base)
    cargar(base, ahora)
    return True


def venta_viva(base: Base, r: random.Random | None = None) -> int | None:
    """Una venta de ejemplo "recién entrada", para que el panel (y el ojo) se vean vivos mientras no hay tienda."""
    r = r or random.Random()
    prods = [dict(p) for p in base.q("SELECT id, nombre, sku, precio, costo FROM productos "
                                     "WHERE ejemplo = 1 AND activo = 1 AND controla_stock = 1 AND stock >= 2")]
    if not prods:
        return None
    ahora = ahora_ms()
    origen = "web" if r.random() < .62 else "mostrador"
    ult = base.uno("SELECT MAX(CAST(pedido_numero AS INTEGER)) n FROM ventas WHERE ejemplo = 1 AND origen = 'web'")["n"] or 1180
    v = _armar_venta(r, ahora, origen, prods, ult + 1, ahora)
    with base.transaccion():
        saldos = {p["id"]: p["stock"] for p in base.con.execute(
            f"SELECT id, stock FROM productos WHERE id IN ({','.join('?' * len(v['items']))})", [i["producto_id"] for i in v["items"]])}
        vid = _guardar_venta(base, v, saldos)
        for pid, saldo in saldos.items():
            base.con.execute("UPDATE productos SET stock = ?, modificado = ? WHERE id = ?", (saldo, ahora, pid))
    return vid
