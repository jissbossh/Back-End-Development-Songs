from flask import Flask, jsonify, request
from pymongo import MongoClient
import os

app = Flask(__name__)

# Conexión a MongoDB (usando variable de entorno para OpenShift)
MONGO_URI = os.getenv('MONGODB_SERVICE', 'mongodb://localhost:27017')
client = MongoClient(MONGO_URI)
db = client.songsdb

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "OK"})

@app.route('/song', methods=['GET'])
def get_songs():
    songs = list(db.songs.find({}, {'_id': 0}))
    return jsonify(songs)

@app.route('/song/<int:id>', methods=['GET'])
def get_song(id):
    song = db.songs.find_one({'id': id}, {'_id': 0})
    return (jsonify(song), 200) if song else (jsonify({"message": "Song not found"}), 404)

@app.route('/song', methods=['POST'])
def add_song():
    new_song = request.get_json()
    db.songs.insert_one(new_song)
    return jsonify(new_song), 201

@app.route('/song/<int:id>', methods=['PUT'])
def update_song(id):
    updated = db.songs.update_one({'id': id}, {'$set': request.get_json()})
    if updated.matched_count == 0:
        return jsonify({"message": "Song not found"}), 404
    return jsonify(request.get_json()), 200

@app.route('/song/<int:id>', methods=['DELETE'])
def delete_song(id):
    deleted = db.songs.delete_one({'id': id})
    if deleted.deleted_count == 0:
        return jsonify({"message": "Song not found"}), 404
    return '', 204

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)