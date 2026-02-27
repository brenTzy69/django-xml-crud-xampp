import xml.etree.ElementTree as ET
from django.http import HttpResponse

def xml_response(xml_string: str, status=200):
    return HttpResponse(xml_string, content_type="application/xml", status=status)

def escape_xml(s: str):
    if s is None:
        return ""
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
         .replace('"', "&quot;")
         .replace("'", "&apos;")
    )

def error_xml(message: str):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>ERROR</status>
  <message>{escape_xml(message)}</message>
</response>"""

def parse_xml_body(request):
    try:
        body = request.body.decode("utf-8").strip()
        if not body:
            return None, "Empty request body. XML required."
        root = ET.fromstring(body)
        data = {}
        for child in root:
            data[child.tag] = child.text
        return data, None
    except ET.ParseError:
        return None, "Invalid XML format."
    except Exception as e:
        return None, f"XML parsing error: {str(e)}"