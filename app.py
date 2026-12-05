from flask import Flask

app = Flask(__name__)

@app.route("/")
def anasayfa():
    return "Merhaba, Ne Giysem uygulamasi calisiyor!"

if __name__ == "__main__":
    app.run(debug=True)