from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Product
from .xml_utils import xml_response, parse_xml_body, error_xml, escape_xml

def product_to_xml(p: Product):
    return f"""
  <product>
    <id>{p.id}</id>
    <name>{escape_xml(p.name)}</name>
    <category>{escape_xml(p.category)}</category>
    <price>{p.price}</price>
  </product>
""".strip()

@csrf_exempt
def products_collection(request):
    # READ ALL
    if request.method == "GET":
        products = Product.objects.all().order_by("id")
        items = "\n".join(product_to_xml(p) for p in products)
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<products>
{items}
</products>"""
        return xml_response(xml)

    # CREATE
    if request.method == "POST":
        data, err = parse_xml_body(request)
        if err:
            return xml_response(error_xml(err), status=400)

        required = ["name", "category", "price"]
        missing = [f for f in required if f not in data or not data[f]]
        if missing:
            return xml_response(error_xml(f"Missing fields: {', '.join(missing)}"), status=400)

        try:
            price_val = float(data["price"])
        except:
            return xml_response(error_xml("price must be a number."), status=400)

        try:
            p = Product.objects.create(
                name=data["name"],
                category=data["category"],
                price=price_val
            )
        except Exception as e:
            return xml_response(error_xml(f"Database error: {str(e)}"), status=400)

        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>CREATED</status>
{product_to_xml(p)}
</response>"""
        return xml_response(xml, status=201)

    return xml_response(error_xml("Method not allowed."), status=405)


@csrf_exempt
def product_detail(request, product_id):
    p = get_object_or_404(Product, id=product_id)

    # READ ONE
    if request.method == "GET":
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>OK</status>
{product_to_xml(p)}
</response>"""
        return xml_response(xml)

    # UPDATE
    if request.method == "PUT":
        data, err = parse_xml_body(request)
        if err:
            return xml_response(error_xml(err), status=400)

        if "name" in data and data["name"]:
            p.name = data["name"]
        if "category" in data and data["category"]:
            p.category = data["category"]
        if "price" in data and data["price"]:
            try:
                p.price = float(data["price"])
            except:
                return xml_response(error_xml("price must be a number."), status=400)

        try:
            p.save()
        except Exception as e:
            return xml_response(error_xml(f"Database error: {str(e)}"), status=400)

        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>UPDATED</status>
{product_to_xml(p)}
</response>"""
        return xml_response(xml)

    # DELETE
    if request.method == "DELETE":
        p.delete()
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>DELETED</status>
  <message>Product deleted successfully.</message>
</response>"""
        return xml_response(xml)

    return xml_response(error_xml("Method not allowed."), status=405)