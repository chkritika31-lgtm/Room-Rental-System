
from flask import Flask, render_template
from flask_cors import CORS

from config import Config
from extensions import mysql, bcrypt

from routes.auth import auth_bp
from routes.user import user_bp
from routes.property import property_bp
from routes.admin import admin_bp


from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "pages"),
    static_folder=str(BASE_DIR / "frontend"),
    static_url_path="/static"
)

# Load configuration
app.config.from_object(Config)

# Secret key for sessions and flash messages
app.config["SECRET_KEY"] = "room_rental_secret_key_2026"

# Enable CORS
CORS(app)

# Initialize extensions
mysql.init_app(app)
bcrypt.init_app(app)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(user_bp)
app.register_blueprint(property_bp)
app.register_blueprint(admin_bp)


@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
