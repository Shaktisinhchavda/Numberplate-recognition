import string
import easyocr
import re
# Initialize the OCR reader
reader = easyocr.Reader(['en'], gpu=False)




def get_car(license_plate,vehicle_track_ids):
    """
    Retrieve the vehicle coordinates and ID based on the license plate coordinates.

    Args:
        license_plate (tuple): Tuple containing the coordinates of the license plate (x1, y1, x2, y2, score, class_id).
        vehicle_track_ids (list): List of vehicle track IDs and their corresponding coordinates.

    Returns:
        tuple: Tuple containing the vehicle coordinates (x1, y1, x2, y2) and ID.
    """
    [x1, y1, x2, y2, score, class_id] = license_plate
    FoundIt = False
    for j in range(len(vehicle_track_ids)):
        xcar1,ycar1,xcar2,ycar2,car_id = vehicle_track_ids[j]
        if x1> xcar1 and y1 > ycar1 and x2 < xcar2 and y2 < ycar2:
            FoundIt = True
            car_indx = j
            break
    if FoundIt:

        return vehicle_track_ids[car_indx]

    return -1,-1,-1,-1,-1




def license_complies_format(text):
    """
    Check if the license plate text matches Indian license plate format:
    2 letters, 2 digits, 1–2 letters, 4 digits (e.g., GJ01AB1234)

    Args:
        text (str): License plate string.

    Returns:
        bool: True if valid Indian format.
    """
    pattern = r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$'
    return re.match(pattern, text.upper()) is not None
    

def format_license(text):
    """
    Fix common OCR mistakes using known mappings for Indian plates.
    E.g., 'GJ0IA8123' → 'GJ01AA123'

    Args:
        text (str): Raw license plate text from OCR.

    Returns:
        str: Cleaned-up license plate text.
    """
    dict_char_to_int = {'O': '0', 'I': '1', 'J': '3', 'A': '4', 'G': '6', 'S': '5'}
    dict_int_to_char = {'0': 'O', '1': 'I', '3': 'J', '4': 'A', '6': 'G', '5': 'S'}

    text = text.upper()
    corrected = ''
    for ch in text:
        if ch in dict_char_to_int:
            corrected += dict_char_to_int[ch]
        elif ch in dict_int_to_char:
            corrected += dict_int_to_char[ch]
        else:
            corrected += ch
    return corrected


def read_license_plate(license_plate):
    detections = reader.readtext(license_plate)

    for detection in detections:
        bbox, text, score = detection
        text = text.upper().replace(' ', '')
        
        # 🔁 TEMPORARY: log all detections
        print(f"OCR Raw: {text} | Score: {score}")
        
        # 🔁 Replace this:
        # if license_complies_format(text):
        #     return format_license(text), score
        
        # 🔁 With this (for debugging only):
        return format_license(text), score

    return None, None



def write_csv(results, output_path):
    """
    Write the results to a CSV file.

    Args:
        results (dict): Dictionary containing the results.
        output_path (str): Path to the output CSV file.
    """
    with open(output_path, 'w') as f:
        f.write('{},{},{},{},{},{},{}\n'.format('frame_nmr', 'car_id', 'car_bbox',
                                                'license_plate_bbox', 'license_plate_bbox_score', 'license_number',
                                                'license_number_score'))

        for frame_nmr in results.keys():
            for car_id in results[frame_nmr].keys():
                print(results[frame_nmr][car_id])
                if 'car' in results[frame_nmr][car_id].keys() and \
                   'license_plate' in results[frame_nmr][car_id].keys() and \
                   'text' in results[frame_nmr][car_id]['license_plate'].keys():
                    f.write('{},{},{},{},{},{},{}\n'.format(frame_nmr,
                                                            car_id,
                                                            '[{} {} {} {}]'.format(
                                                                results[frame_nmr][car_id]['car']['bbox'][0],
                                                                results[frame_nmr][car_id]['car']['bbox'][1],
                                                                results[frame_nmr][car_id]['car']['bbox'][2],
                                                                results[frame_nmr][car_id]['car']['bbox'][3]),
                                                            '[{} {} {} {}]'.format(
                                                                results[frame_nmr][car_id]['license_plate']['bbox'][0],
                                                                results[frame_nmr][car_id]['license_plate']['bbox'][1],
                                                                results[frame_nmr][car_id]['license_plate']['bbox'][2],
                                                                results[frame_nmr][car_id]['license_plate']['bbox'][3]),
                                                            results[frame_nmr][car_id]['license_plate']['bbox_score'],
                                                            results[frame_nmr][car_id]['license_plate']['text'],
                                                            results[frame_nmr][car_id]['license_plate']['text_score'])
                            )
        f.close()