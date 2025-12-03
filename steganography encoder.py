
image_file = input("enter image file path \n")
secret_message = input("enter secret message \n")
new_image_file = input("enter the file path where you want your new image saved \n")

try:
    with open(image_file, "rb") as file:
        image_data = bytearray(file.read())
except FileNotFoundError:
    print("File not found")
    exit()
except Exception as error:
    print("Error:", error)
    exit()

if (len(image_data) < 54) or (image_data[0] != ord("B")) or (image_data[1] != ord("M")):
    print("file too small / not BMP image")
    exit()

offset = int.from_bytes(image_data[10:14], byteorder= "little")
width = int.from_bytes(image_data[18:22], byteorder="little")
height = int.from_bytes(image_data[22:26], byteorder="little")
BPP = int.from_bytes(image_data[28:30], byteorder="little")

if BPP != 24:
    print("image should be 24bit BMP")
    exit()

end_message = "12end34"
new_secret_message = secret_message + end_message

binary_conversion = ""
for i in new_secret_message:
    binary_conversion += format(ord(i), "08b")

bytes_per_row = width * 3
remainder = bytes_per_row % 4
padding = 0
if remainder != 0:
    padding = 4 - remainder

total_pixels = width * height
maximum_bits = 3 * total_pixels

if len(binary_conversion) > maximum_bits:
    print("Message too big")
    exit()

def change_LSB(byte_value, bit):
    if bit == "1":
        byte_value = byte_value | 1
    else:
        byte_value = byte_value & 254
    return byte_value

bit_index = 0

row_size = bytes_per_row + padding
for row in range(height):
    start = offset + (height - 1 - row) * row_size 
    for pixel in range(width):
        pixel_place = start + (pixel * 3)
        
        blue = image_data[pixel_place]
        green = image_data[pixel_place + 1]
        red = image_data[pixel_place + 2]

        if bit_index < len(binary_conversion):
            current_bit = binary_conversion[bit_index]
            blue = change_LSB(blue, current_bit)
            bit_index += 1

        if bit_index < len(binary_conversion):
            current_bit = binary_conversion[bit_index]
            green = change_LSB(green, current_bit)
            bit_index += 1

        if bit_index < len(binary_conversion):
            current_bit = binary_conversion[bit_index]
            red = change_LSB(red, current_bit)
            bit_index += 1

        image_data[pixel_place] = blue
        image_data[pixel_place + 1] = green
        image_data[pixel_place + 2] = red

        if bit_index >= len(binary_conversion):
            break
    if bit_index >= len(binary_conversion):
        break

try:
    with open(new_image_file, "wb") as file:
        file.write(image_data)
        print("File saved")
except Exception as error:
    print(f"Couldnt save file: {error}")
    exit()

try:
    with open(new_image_file, "rb") as file:
        print("successful")
except Exception as error:
    print("Error accessing file")