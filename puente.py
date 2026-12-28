import http.server,socketserver,urllib.request,urllib.parse,json
BASE="".join(["ht","tps://raw.gith","ubuserco","ntent.c","om/ITXFacundo/McmodsCixers-Catalog/main/"])
def get_items():
 raw=json.loads(urllib.request.urlopen(BASE+"catalog.json").read().decode())
 items=raw if isinstance(raw,list) else raw.get("items",[])
 for idx,it in enumerate(items): it.setdefault("id",idx)
 return items
class H(http.server.BaseHTTPRequestHandler):
 def do_GET(s):
  pr=urllib.parse.urlparse(s.path)
  qs=urllib.parse.parse_qs(pr.query)
  print("PS4:",s.path)
  try:
   items=get_items()
   if "browse" in pr.path or "catalog" in pr.path:
    q=qs.get("q",[""]).pop().lower()
    res=[i for i in items if q in i.get("name","").lower() or q in i.get("tags","").lower()] if q else items
    out=json.dumps({"items":res,"total":len(res),"page":1,"pages":1,"has_more":False}).encode()
    s.send_response(200)
    s.send_header("Content-Type","application/json")
    s.send_header("Content-Length",str(len(out)))
    s.end_headers()
    s.wfile.write(out)
   elif "/download/" in pr.path:
    idx=int(pr.path.split("/download/")[-1])
    it=next((i for i in items if i.get("id")==idx),items[idx])
    fn=it.get("file") or it.get("url","").split("/")[-1]
    u=BASE+(fn if fn.startswith("addons/") else "addons/"+fn)
    print("Descargando:",u)
    d=urllib.request.urlopen(u).read()
    s.send_response(200)
    s.send_header("Content-Type","application/octet-stream")
    s.send_header("Content-Disposition","attachment; filename="+fn.split("/")[-1])
    s.send_header("Content-Length",str(len(d)))
    s.end_headers()
    s.wfile.write(d)
   else:
    s.send_error(404)
  except Exception as e:
   print("Error:",e)
   s.send_error(404)
socketserver.TCPServer.allow_reuse_address=True
with socketserver.TCPServer(("0.0.0.0",8080),H) as httpd:
 print("Servidor PC listo en 8080")
 httpd.serve_forever()
