from flask import Flask
from controllers.laberinto_controller import index, juego, api_resolver

app = Flask(__name__)

app.add_url_rule("/", view_func=index)
app.add_url_rule("/juego/<int:nivel>", view_func=juego)
app.add_url_rule("/api/resolver/<int:nivel>", view_func=api_resolver)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
