from odoo import http
from odoo.http import request
from werkzeug.utils import redirect
import time, hmac, hashlib, base64, json

BASE = "https://demo-linknet.vercel.app"

class LinknetController(http.Controller):

    @http.route("/linknet/_ping", type="http", auth="public", website=True, csrf=False)
    def ping(self, **kw):
        return request.make_response("OK", headers=[("Content-Type", "text/plain")])

    @http.route("/linknet/open", type="http", auth="user", website=True, csrf=False)
    def open(self, **kw):
        return redirect(BASE)

    @http.route("/linknet/autopost", type="http", auth="user", website=True, csrf=False)
    def autopost(self, **kw):
        IrConfig = request.env["ir.config_parameter"].sudo()
        username = IrConfig.get_param("linknet.username", default="admin")
        password = IrConfig.get_param("linknet.password", default="admin123")
        login_url = f"{BASE}/login"
        next_url  = f"{BASE}/dashboard"
        html = f"""
        <html><body>
        <p>Redirecting to Linknet…</p>
        <form id="f" action="{login_url}" method="post">
           <input type="hidden" name="username" value="{username}">
           <input type="hidden" name="password" value="{password}">
           <input type="hidden" name="next" value="{next_url}">
        </form>
        <script>document.getElementById('f').submit();</script>
        </body></html>
        """
        return request.make_response(html, headers=[("Content-Type", "text/html")])

    @http.route("/linknet/sso", type="http", auth="user", website=True, csrf=False)
    def sso(self, **kw):
        IrConfig = request.env["ir.config_parameter"].sudo()
        secret = IrConfig.get_param("linknet.sso_secret")
        if not secret:
            return redirect(BASE)

        user_login = request.env.user.login
        ts = int(time.time())
        payload = {"u": user_login, "ts": ts, "next": "/dashboard"}
        payload_json = json.dumps(payload, separators=(",", ":"))
        sig = hmac.new(secret.encode(), payload_json.encode(), hashlib.sha256).hexdigest()
        token_blob = f"{payload_json}::{sig}".encode()
        token = base64.urlsafe_b64encode(token_blob).decode()
        return redirect(f"{BASE}/sso/odoo?token={token}")
