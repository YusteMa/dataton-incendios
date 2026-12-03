"""Lector mínimo de ficheros PC-Axis (.px) del IAEST, sin dependencias.

Devuelve una lista de dicts en formato largo: una fila por combinación de
dimensiones, con la clave "valor" (float o None si es ".." / "-").
Orden de DATA en PC-Axis: dimensiones del STUB y luego del HEADING,
la última dimensión es la que varía más rápido.
"""
import itertools
import re


def _lista(texto):
    return re.findall(r'"([^"]*)"', texto)


def leer_px(ruta, encoding="latin1"):
    txt = open(ruta, encoding=encoding).read()
    claves = {}
    for m in re.finditer(r'([A-Z-]+)(?:\("([^"]*)"\))?\s*=(.*?);', txt, re.S):
        clave, sub, valor = m.group(1), m.group(2), m.group(3)
        if clave == "DATA":
            break
        claves[(clave, sub)] = valor
    stub = _lista(claves.get(("STUB", None), ""))
    heading = _lista(claves.get(("HEADING", None), ""))
    dims = stub + heading
    valores = {d: [v.strip() for v in _lista(claves[("VALUES", d)])] for d in dims}

    datos_txt = txt.split("DATA=", 1)[1].rsplit(";", 1)[0]
    datos = re.findall(r'"[^"]*"|[^\s"]+', datos_txt)
    combinaciones = list(itertools.product(*(valores[d] for d in dims)))
    if len(datos) != len(combinaciones):
        raise ValueError(f"{ruta}: {len(datos)} datos vs {len(combinaciones)} celdas")

    filas = []
    for combo, bruto in zip(combinaciones, datos):
        bruto = bruto.strip('"')
        try:
            v = float(bruto)
        except ValueError:
            v = None  # "..", "-", etc.
        fila = dict(zip(dims, combo))
        fila["valor"] = v
        filas.append(fila)
    return filas, claves
