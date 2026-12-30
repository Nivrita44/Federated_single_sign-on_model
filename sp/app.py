
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.middleware.proxy_fix import ProxyFix
from collections import Counter
from onelogin.saml2.response import OneLogin_Saml2_Response
from onelogin.saml2.auth import OneLogin_Saml2_Auth
from onelogin.saml2.settings import OneLogin_Saml2_Settings
from pathlib import Path
import json

app = Flask(__name__)

# Trust HTTPS and hostname information forwarded by Caddy
app.wsgi_app = ProxyFix(
    app.wsgi_app,
    x_for=1,
    x_proto=1,
    x_host=1,
    x_port=1
)

app.secret_key = "cse722-project2-development-secret-change-later"
BASE_DIR = Path(__file__).resolve().parent
SAML_SETTINGS_PATH = BASE_DIR / "saml" / "settings.json"


def load_saml_settings():
    with open(SAML_SETTINGS_PATH, encoding="utf-8") as file:
        return json.load(file)


def prepare_flask_request(req):
    return {
        "https": "on" if req.scheme == "https" else "off",
        "http_host": req.host,
        "server_port": req.environ.get("SERVER_PORT", "443"),
        "script_name": req.path,
        "get_data": req.args.copy(),
        "post_data": req.form.copy(),
        "query_string": req.query_string
    }


def init_saml_auth(req):
    return OneLogin_Saml2_Auth(
        prepare_flask_request(req),
        old_settings=load_saml_settings()
    )


@app.route("/")
def home():
    if session.get("user"):
        return redirect(url_for("service1"))

    requested_service = {
        "service1": "Service 1",
        "service2": "Service 2"
    }.get(session.get("next_service"))

    return render_template(
        "home.html",
        login_required=request.args.get("login_required") == "1",
        requested_service=requested_service
    )
@app.route("/login")
def login():
    auth = init_saml_auth(request)

    return redirect(auth.login())

@app.route("/acs", methods=["POST"])
def acs():
    auth = init_saml_auth(request)

    try:
        # Process and validate the SAML Response
        auth.process_response()

    except Exception as e:
        print("\n========== SAML PROCESSING ERROR ==========")
        print("Exception type:", type(e).__name__)
        print("Exception message:", str(e))
        print("SAML errors:", auth.get_errors())
        print("Last error reason:", auth.get_last_error_reason())
        print("Response XML available:", bool(auth.get_last_response_xml()))
        print("===========================================\n")

        return "SAML response processing failed. Check Flask terminal.", 400

    # Check for SAML validation errors
    errors = auth.get_errors()

    if errors:
        print("\n========== SAML VALIDATION ERRORS ==========")
        print("Errors:", errors)
        print("Reason:", auth.get_last_error_reason())
        print("============================================\n")

        return f"SAML authentication failed: {errors}", 400

    # Confirm that the user is authenticated
    if not auth.is_authenticated():
        return "Authentication failed.", 401

    # Retrieve the authenticated user's identity and attributes
    try:
        user_attributes = auth.get_attributes()

        print("\n========== SAML USER ATTRIBUTES ==========")
        print("Attribute names:", list(user_attributes.keys()))
        print("==========================================\n")

    except Exception as e:
        print("\n========== ATTRIBUTE EXTRACTION ERROR ==========")
        print("Exception type:", type(e).__name__)
        print("Exception message:", str(e))
        print("================================================\n")

        return "Unable to extract SAML user attributes. Check Flask terminal.", 400

    # Store authenticated user information in the Flask session
    session["user"] = {
        "name_id": auth.get_nameid(),
        "attributes": user_attributes,
        "session_index": auth.get_session_index(),
        "name_id_format": auth.get_nameid_format()
    }
    next_service = session.pop("next_service", "service1")

    if next_service not in ["service1", "service2"]:
     next_service = "service1"

    return redirect(url_for(next_service))

@app.route("/service1")
def service1():
    user = session.get("user")

    if not user:
        session["next_service"] = "service1"
        return redirect(url_for("home", login_required=1))

    return render_template(
        "service.html",
        service_name="Service 1",
        user=user
    )


@app.route("/service2")
def service2():
    user = session.get("user")

    if not user:
        session["next_service"] = "service2"
        return redirect(url_for("home", login_required=1))

    return render_template(
        "service.html",
        service_name="Service 2",
        user=user
    )
@app.route("/metadata")
def metadata():
    try:
        saml_settings = load_saml_settings()

        settings = OneLogin_Saml2_Settings(
            settings=saml_settings,
            sp_validation_only=True
        )

        metadata_xml = settings.get_sp_metadata()

        errors = settings.validate_metadata(metadata_xml)

        if errors:
            print("Metadata validation errors:", errors)
            return "SP metadata validation failed.", 500

        return app.response_class(
            metadata_xml,
            mimetype="application/samlmetadata+xml"
        )

    except Exception as e:
        print("Metadata generation error:", str(e))
        return "Unable to generate SP metadata. Check Flask terminal.", 500

@app.route("/logout")
def logout():
    user = session.get("user")

    if not user:
        session.clear()
        return redirect(url_for("home"))

    auth = init_saml_auth(request)

    try:
        logout_url = auth.logout(
            return_to=url_for("home", _external=True),
            name_id=user.get("name_id"),
            session_index=user.get("session_index"),
            name_id_format=user.get("name_id_format")
        )

        return redirect(logout_url)

    except Exception as e:
        print("SAML logout error:", str(e))
        return "Unable to initiate SAML logout.", 500

@app.route("/sls", methods=["GET", "POST"])
def sls():
    auth = init_saml_auth(request)

    try:
        redirect_url = auth.process_slo(
            keep_local_session=False
        )

        errors = auth.get_errors()

        if errors:
            print("SAML logout errors:", errors)
            print("Reason:", auth.get_last_error_reason())

            return "SAML logout processing failed.", 400

        # Explicitly clear the Flask session
        session.clear()

        print("SAML Single Logout successful.")
        print("Flask session cleared successfully.")

        if redirect_url:
            return redirect(redirect_url)

        return redirect(url_for("home"))

    except Exception as e:
        print("SAML SLO exception:", str(e))
        return "SAML logout failed. Check Flask terminal.", 400
   
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
