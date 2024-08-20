from flask import Flask, Blueprint, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)


class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f'<Result {self.id}>'


bp = Blueprint('web', __name__)

@bp.route('/trr/result', methods=['POST'])
def create_result():
    data = request.json.get('data', '')
    if not data:
        return jsonify({'error': 'Data is required'}), 400
    
    result = Result(data=data)
    db.session.add(result)
    db.session.commit()
    
    return jsonify({'id': result.id, 'data': result.data}), 201


app.register_blueprint(bp)


with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)
