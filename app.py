from flask import Flask, render_template, request, jsonify
import hashlib
import os
from blockchain import Blockchain

app = Flask(__name__)

# Upload folder
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create uploads folder if not exists
if not os.path.exists('uploads'):
    os.makedirs('uploads')

# Initialize blockchain
bc = Blockchain()

# Hash function
def generate_hash(file):
    file_data = file.read()
    return hashlib.sha256(file_data).hexdigest()

# Home page
@app.route('/')
def home():
    return render_template('index.html')


# Upload page (GET)
@app.route('/upload', methods=['GET'])
def upload_page():
    return render_template('upload.html')


# Upload API (POST - AJAX)
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('file')

    if not file or file.filename == '':
        return jsonify({"error": "No file selected ❌"})

    # Save file
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    # Generate hash
    with open(filepath, 'rb') as f:
        file_hash = generate_hash(f)

    # Add to blockchain
    bc.add_block(file_hash)

    # Prepare blockchain data
    chain_data = [
        {"index": b.index, "data": b.data}
        for b in bc.chain
    ]

    return jsonify({
        "message": "Certificate Stored Successfully ✅",
        "hash": file_hash,
        "chain": chain_data
    })


# Verify page (GET)
@app.route('/verify', methods=['GET'])
def verify_page():
    return render_template('verify.html')


# Verify API (POST - AJAX)
@app.route('/verify', methods=['POST'])
def verify():
    file = request.files.get('file')

    if not file:
        return jsonify({"error": "No file selected ❌"})

    file_hash = generate_hash(file)

    if bc.is_valid(file_hash):
        result = "Valid Certificate ✅"
    else:
        result = "Fake Certificate ❌"

    return jsonify({
        "message": result,
        "hash": file_hash
    })


# Run app
if __name__ == '__main__':
    app.run(debug=True)