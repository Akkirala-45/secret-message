from PIL import Image

def text_to_binary(text):
    # Convert string into an 8-bit binary string array
    return [format(ord(char), '08b') for char in text]

def encode_text_in_image(image_path, secret_text, output_path="encoded_secret.png"):
    img = Image.open(image_path).convert('RGB')
    pixels = img.load()
    
    # Append a unique delimiter pattern so the decoder knows when to stop reading
    binary_secret = "".join(text_to_binary(secret_text + "###END###"))
    data_index = 0
    data_len = len(binary_secret)
    
    width, height = img.size
    print(f"🔒 Encoding data payload into pixels ({data_len} bits)...")
    
    for y in range(height):
        for x in range(width):
            if data_index < data_len:
                r, g, b = pixels[x, y]
                
                # Modify the Least Significant Bit (LSB) of the Red pixel channel
                # Using standard bitwise logic: clear bit, then OR with the data bit
                r = (r & ~1) | int(binary_secret[data_index])
                data_index += 1
                
                pixels[x, y] = (r, g, b)
            else:
                break
                
    img.save(output_path)
    print(f"💾 Encoded secret saved completely to: '{output_path}'")

def decode_text_from_image(image_path):
    img = Image.open(image_path).convert('RGB')
    pixels = img.load()
    
    binary_data = ""
    width, height = img.size
    print("🔓 Extracting binary matrix headers from pixel map...")
    
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            # Read the absolute trailing bit of the Red integer channel
            binary_data += str(r & 1)
            
    # Unpack the binary strings into standard characters 8 bits at a time
    all_chars = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        all_chars.append(chr(int(byte, 2)))
        
    full_extracted_string = "".join(all_chars)
    
    # Locate the unique delimiter to strip away padding bytes safely
    if "###END###" in full_extracted_string:
        return full_extracted_string.split("###END###")[0]
    return "❌ Error: No clean steganography signature discovered."

if __name__ == "__main__":
    # 1. Generate a raw placeholder image for local testing
    test_img_path = "source_canvas.png"
    img = Image.new('RGB', (100, 100), color=(140, 20, 200))
    img.save(test_img_path)
    
    # 2. Execute process loop
    secret_payload = "System Override Code: Alpha-99"
    encode_text_in_image(test_img_path, secret_payload, "vault_output.png")
    
    decoded_message = decode_text_from_image("vault_output.png")
    print(f"\n✨ Decoded Output Result: '{decoded_message}'")
