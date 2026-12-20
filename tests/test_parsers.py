"""Pruebas unitarias del motor de parseo y filtrado estricto (Departamentos MDP)."""

import unittest

from scraper.parsers import parse_property_html


def _make_html(
    title: str,
    body: str,
    image: str = "https://example.com/foto1.jpg",
    address: str = "Av. Colón 2400, Mar del Plata",
) -> str:
    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
      <title>{title}</title>
      <meta property="og:image" content="{image}" />
    </head>
    <body>
      <h1>{title}</h1>
      <div class="direccion">{address}</div>
      <main>{body}</main>
    </body>
    </html>
    """


class TestDepartmentParser(unittest.TestCase):
    def test_accepts_valid_department_without_patio(self):
        html = _make_html(
            title="Departamento 3 ambientes en Venta con cochera en Mar del Plata",
            body=(
                "Excelente departamento al frente con balcón. Precio: U$S 118.000. "
                "Cuenta con 2 dormitorios, 1 cochera cubierta, 82 m2 cubiertos. "
                "Apto crédito hipotecario."
            ),
        )
        res = parse_property_html(
            "https://inmo.com.ar/departamento-venta-123",
            html,
            "Inmobiliaria Ejemplo",
            "https://estudioinmobiliariopropiedades.com.ar/ficha/ejemplo/",
        )
        self.assertIsNotNone(res)
        self.assertEqual(res["property_type"], "Departamento")
        self.assertEqual(res["price_usd"], 118000)
        self.assertEqual(res["bedrooms"], 2)
        self.assertEqual(res["garages"], 1)
        self.assertEqual(res["built_area_m2"], 82)
        self.assertFalse(res["has_patio"])
        self.assertTrue(res["apto_credito"])

    def test_accepts_semipiso_matching_criteria(self):
        html = _make_html(
            title="Semipiso 4 ambientes en venta La Perla",
            body="USD 135.000. 3 dormitorios, cochera fija, 98 m2 cubiertos. Apto crédito.",
        )
        res = parse_property_html("https://inmo.com/semipiso-1", html, "Inmo")
        self.assertIsNotNone(res)
        self.assertEqual(res["property_type"], "Departamento")

    def test_rejects_house_chalet_ph_duplex(self):
        body = "USD 110.000. 2 dormitorios, cochera, 90 m2 cubiertos, patio, apto crédito."
        for title in (
            "Casa en venta Mar del Plata",
            "Chalet 3 ambientes en venta",
            "PH en venta Mar del Plata",
            "Duplex en venta Mar del Plata",
        ):
            html = _make_html(title=title, body=body)
            self.assertIsNone(parse_property_html("https://inmo.com/no-depto", html, "Inmo"))

    def test_rejects_price_out_of_range(self):
        low = _make_html(
            title="Departamento en venta",
            body="USD 75.000. 2 dormitorios, cochera, 80 m2 cubiertos, apto crédito.",
        )
        high = _make_html(
            title="Departamento en venta",
            body="USD 155.000. 3 dormitorios, cochera, 110 m2 cubiertos, apto crédito.",
        )
        self.assertIsNone(parse_property_html("https://inmo.com/1", low, "Inmo"))
        self.assertIsNone(parse_property_html("https://inmo.com/2", high, "Inmo"))

    def test_rejects_reserved_or_sold(self):
        reserved = _make_html(
            title="RESERVADO - Departamento en venta Mar del Plata",
            body="USD 110.000. 2 dormitorios, cochera, 80 m2 cubiertos, apto crédito.",
        )
        sold = _make_html(
            title="Departamento en venta Mar del Plata",
            body="Estado: VENDIDO. USD 115.000. 2 dormitorios, cochera, 85 m2 cubiertos, apto crédito.",
        )
        self.assertIsNone(parse_property_html("https://inmo.com/res", reserved, "Inmo"))
        self.assertIsNone(parse_property_html("https://inmo.com/sold", sold, "Inmo"))

    def test_rejects_excluded_neighborhoods(self):
        body = "USD 110.000. 2 dormitorios, 1 cochera, 80 m2 cubiertos, apto crédito."
        for addr in (
            "Playa Serena",
            "Chapadmalal",
            "San Patricio",
            "San Jacinto",
            "Sierra de los Padres",
            "La Florida",
            "Faro Norte",
            "Los Acantilados",
            "El Sosiego",
            "Mar de Cobo",
            "Alfar",
            "Bosque Peralta Ramos",
            "Alto Camet",
            "Estación Camet",
        ):
            html = _make_html(title="Departamento en venta", body=body, address=addr)
            self.assertIsNone(parse_property_html("https://inmo.com/depto-x", html, "Inmo"), addr)


if __name__ == "__main__":
    unittest.main()
