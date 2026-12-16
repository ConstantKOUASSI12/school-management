"""Point d'entrée : lance le serveur de développement Flask."""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
