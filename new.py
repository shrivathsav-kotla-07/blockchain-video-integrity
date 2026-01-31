from flask import Flask, request, jsonify, render_template
import cv2
import numpy as np
import os
import hashlib
import json
from datetime import datetime
import time
import threading

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Simplified Block class without Merkle root
class Block:
    def __init__(self, index, video_hash, prev_hash, timestamp):
        self.index = index
        self.video_hash = video_hash
        self.prev_hash = prev_hash
        self.timestamp = timestamp
        self.block_hash = self.calculate_block_hash()

    def calculate_block_hash(self):
        block_string = json.dumps({
            'index': self.index,
            'video_hash': self.video_hash,
            'prev_hash': self.prev_hash,
            'timestamp': self.timestamp
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

# Initialize blockchain with genesis block
blockchain = [Block(0, 'genesis', '0', str(datetime.now()))]
video_segments = []

@app.route('/')
def index():
    return render_template('one.html')

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'file' not in request.files:
        return "No file part", 400
    file = request.files['file']
    if file.filename == '':
        return 'No selected file', 400
    if file:
        filename = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filename)
        process_new_video(filename)
        return 'File uploaded successfully!', 200

@app.route('/blockchain', methods=['GET'])
def get_blockchain():
    return jsonify({
        'blockchain': [{'index': block.index, 
                      'video_hash': block.video_hash, 
                      'prev_hash': block.prev_hash, 
                      'block_hash': block.block_hash, 
                      'timestamp': block.timestamp} for block in blockchain]
    }), 200

def process_new_video(filename):
    # Read the video and hash it
    with open(filename, 'rb') as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()
    video_segments.append(file_hash)

    # Create a new block for this video hash
    new_block = Block(len(blockchain), file_hash, blockchain[-1].block_hash, str(datetime.now()))
    blockchain.append(new_block)

# Function to monitor the uploads folder for new files and process them
def monitor_uploads():
    processed_files = set()
    while True:
        files_in_folder = set(os.listdir(UPLOAD_FOLDER))
        new_files = files_in_folder - processed_files
        for file in new_files:
            processed_files.add(file)
            process_new_video(os.path.join(UPLOAD_FOLDER, file))
        time.sleep(5)  # Check every 5 seconds for new files

if __name__ == '__main__':
    # Start the monitoring thread
    monitoring_thread = threading.Thread(target=monitor_uploads, daemon=True)
    monitoring_thread.start()

    app.run(debug=True, threaded=True)