import os

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# DB_USER = os.getenv('DB_USER', 'root')
# DB_PASS = os.getenv('DB_PASSWORD', 'mysecretpassword')
# DB_HOST = os.getenv('DB_HOST', 'db')
# DB_NAME = os.getenv('MARIADB_DATABASE', 'myapi_db')

# app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# db = SQLAlchemy(app)

# class Item(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(80), nullable=False)

#     def to_dict(self):
#         return {"id": self.id, "name": self.name}

# with app.app_context():
#     db.create_all()

@app.route('/')
def home():
    return jsonify({"hello": "world"})

# @app.route('/items')
# def get_items():
#     items = Item.query.all()
#     return jsonify([item.to_dict() for item in items])

# @app.route('/add/<name>')
# def add_item(name):
#     new_item = Item(name=name)
#     db.session.add(new_item)
#     db.session.commit()
#     return jsonify({"message": f"Added {name}", "id": new_item.id})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)

