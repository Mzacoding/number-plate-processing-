import os
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from process_data import process_file  

 
app = Flask(__name__)
 
CORS(app)

 
UPLOAD_FOLDER = 'temp_uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/upload', methods=['POST'])
def upload_file():
    """
    API endpoint to accept a single file upload (XML or JSON).
    The file is saved to a temporary location, processed, and then deleted.
    The processed data is returned as JSON.
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    # Check for a valid file
    if file:
        file_extension = file.filename.split('.')[-1]

        if file_extension.lower() not in ['xml', 'json']:
            return jsonify({"error": "Unsupported file extension. Please upload a JSON or XML file."}), 400

         
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)

        try:
          
            file.save(file_path)

            print(f"Received file: {file.filename}, saved to {file_path}")

             
            processed_records, unclear_images = process_file(file_path)

            # Return the processed data as a JSON response
            return jsonify({
                "status": "success",
                "processed_records": processed_records,
                "unclear_images": unclear_images
            }), 200

        except Exception as e:
            # Catch any processing errors and return an error response
            print(f"Error during file processing: {e}")
            return jsonify({"error": f"Failed to process file: {str(e)}"}), 500

        finally:
            # Ensure the temporary file is deleted
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"Deleted temporary file: {file_path}")

    return jsonify({"error": "An unexpected error occurred."}), 500

@app.route('/approve', methods=['POST'])
def approve_record():
    """
    Simulates the approval of an infringement record.
    """
    data = request.json
    record_id = data.get('recordId')
    
    if not record_id:
        return jsonify({'status': 'error', 'message': 'Missing recordId'}), 400
    
    print(f"Record {record_id} approved.")
    return jsonify({'status': 'success', 'message': f'Record {record_id} approved'}), 200

@app.route('/reject', methods=['POST'])
def reject_record():
    """
    Simulates the rejection of an infringement record.
    """
    data = request.json
    record_id = data.get('recordId')
    reason = data.get('reason', 'No reason provided')

    if not record_id:
        return jsonify({'status': 'error', 'message': 'Missing recordId'}), 400

    print(f"Record {record_id} rejected with reason: {reason}")
    return jsonify({'status': 'success', 'message': f'Record {record_id} rejected'}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)

