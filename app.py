import base64
import os
import sys

def image_to_base64(file_path):
    """
    Reads an image file from the given path, encodes it into a Base64 string,
    and returns the string.
    """
    if not os.path.exists(file_path):
        print(f"Error: The file '{file_path}' does not exist.")
        return None
    
    try:
        with open(file_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            return encoded_string
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

def write_base64_to_file(base64_string, output_file_path):
    """
    Writes a given Base64 string to a text file.
    """
    try:
        with open(output_file_path, "w") as f:
            f.write(base64_string)
        print(f"Successfully wrote Base64 string to '{output_file_path}'")
    except Exception as e:
        print(f"An error occurred while writing to file: {e}")

if __name__ == '__main__':
    # Using your specified path
    image_directory = 'C:\\Users\\nyiko\\number-plate-processing\\images'
    image_filename = 'cr1.webp'
    image_file_path = os.path.join(image_directory, image_filename)
    
    # Define the output text file path
    output_file = 'base64_output.txt'
    
    base64_string = image_to_base64(image_file_path)
    
    if base64_string:
        write_base64_to_file(base64_string, output_file)
 