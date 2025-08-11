import json
import xml.etree.ElementTree as ET
from plate_detector import detect_plate_from_image
import os
import sys

def process_file(file_path):
    processed_records = []
    unclear_images = []

    if file_path.endswith('.xml'):
        processed_records, unclear_images = process_xml(file_path)
    elif file_path.endswith('.json'):
        processed_records, unclear_images = process_json(file_path)
    else:
        print(f"Unsupported file format: {file_path}", file=sys.stderr)

    return processed_records, unclear_images

def process_xml(file_path):
    processed_records = []
    unclear_images = []
    try:
        tree = ET.parse(file_path)
        namespace = {'ns': 'https://ws.enatis.co.za/types'}
        root = tree.getroot()

        for record in root.findall('ns:processCameraFileRequest', namespace):
            infringement = record.find('ns:Infringement', namespace)
            charge = record.find('ns:Charge', namespace)
            officer = record.find('ns:Officer', namespace)
            
            # Convert XML record to a dictionary
            record_dict = {
                'processCameraFileRequest': {
                    'Infringement': {child.tag.split('}')[-1]: child.text for child in infringement.findall('*')},
                    'Charge': {child.tag.split('}')[-1]: child.text for child in charge.findall('*')},
                    'Officer': {child.tag.split('}')[-1]: child.text for child in officer.findall('*')}
                }
            }

            record_id = record_dict['processCameraFileRequest']['Infringement'].get('RefN', 'N/A')
            base64_image_data = record_dict['processCameraFileRequest']['Infringement'].get('VehImage')

            if base64_image_data:
                print(f"--- Processing Record ID: {record_id} ---")
                print("Vehicle image found (Base64 data).")
                detected_plate_text, cropped_base64_image = detect_plate_from_image(base64_image_data)
                
                # Check if a plate was successfully detected
                if detected_plate_text and detected_plate_text not in ["Image decoding failed", "Base64 decoding failed", "No plate detected", "An unexpected error occurred"]:
                    print(f"   Plate detected: {detected_plate_text}")
                    
                    record_dict['processCameraFileRequest']['Infringement']['DetectedPlateText'] = detected_plate_text
                    record_dict['processCameraFileRequest']['Infringement']['CroppedPlateImageBase64'] = cropped_base64_image
                    record_dict['processCameraFileRequest']['Infringement']['ProcessingResult'] = "Success" # Added this line
                    processed_records.append(record_dict)
                else:
                    print(f"   Plate detection failed: {detected_plate_text}")
                    record_dict['processCameraFileRequest']['Infringement']['DetectedPlateText'] = detected_plate_text
                    record_dict['processCameraFileRequest']['Infringement']['CroppedPlateImageBase64'] = cropped_base64_image
                    record_dict['processCameraFileRequest']['Infringement']['ProcessingResult'] = "Image not clear for detection."
                    unclear_images.append(record_dict)
            else:
                print(f"--- Record ID: {record_id} has no image data. Skipping. ---")
                record_dict['processCameraFileRequest']['Infringement']['ProcessingResult'] = "No image data found."
                unclear_images.append(record_dict)

    except Exception as e:
        print(f"An error occurred while processing the XML file: {e}", file=sys.stderr)

    return processed_records, unclear_images

def process_json(file_path):
    processed_records = []
    unclear_images = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if isinstance(data, list):
            for record in data:
                infringement = record.get('processCameraFileRequest', {}).get('Infringement', {})
                record_id = infringement.get('RefN', 'N/A')
                base64_image_data = infringement.get('VehImage')

                if base64_image_data:
                    print(f"--- Processing Record ID: {record_id} ---")
                    print("Vehicle image found (Base64 data).")
                    detected_plate_text, cropped_base64_image = detect_plate_from_image(base64_image_data)
                    
                    if detected_plate_text and detected_plate_text not in ["Image decoding failed", "Base64 decoding failed", "No plate detected", "An unexpected error occurred"]:
                        print(f"   Plate detected: {detected_plate_text}")
                        
                        infringement['DetectedPlateText'] = detected_plate_text
                        infringement['CroppedPlateImageBase64'] = cropped_base64_image
                        infringement['ProcessingResult'] = "Success" # Added this line
                        processed_records.append(record)
                    else:
                        print(f"   Plate detection failed: {detected_plate_text}")
                        infringement['DetectedPlateText'] = detected_plate_text
                        infringement['CroppedPlateImageBase64'] = cropped_base64_image
                        infringement['ProcessingResult'] = "Image not clear for detection."
                        unclear_images.append(record)
                else:
                    print(f"--- Record ID: {record_id} has no image data. Skipping. ---")
                    infringement['ProcessingResult'] = "No image data found."
                    unclear_images.append(record)
        else:
            print("JSON file does not contain a list of records.", file=sys.stderr)

    except Exception as e:
        print(f"An error occurred while processing the JSON file: {e}", file=sys.stderr)

    return processed_records, unclear_images
