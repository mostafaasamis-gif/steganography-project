encoded_message = input("enter encoded image file path \n") 
try:
    with open(encoded_message, "rb") as file:
        message_data = bytearray(file.read())
except FileNotFoundError:
    print("File not found")
    exit()
except Exception as error:
    print("Error:", error)
    exit()

if (len( message_data) < 54) or ( message_data[0] != ord("B") or  message_data[1] != ord("M")):
    print("file too small / not BMP image")
    exit()

offset = int.from_bytes( message_data[10:14], byteorder= "little")
width = int.from_bytes( message_data[18:22], byteorder="little")
height = int.from_bytes( message_data[22:26], byteorder="little")
BPP = int.from_bytes( message_data[28:30], byteorder="little")

if BPP != 24:
    print("image should be 24bit BMP")
    exit()

bytes_per_row = width * 3
remainder = bytes_per_row % 4
padding = 0
if remainder != 0:
    padding = 4 - remainder

total_pixels = width * height
maximum_bits = 3 * total_pixels

def get_LSB(byte_value):
    bit = byte_value & 1
    return str(bit)

message_bits = ""
end_message = "12end34"

row_size = bytes_per_row + padding
for row in range(height):
    start = offset + (height - 1 - row) * row_size
    for pixel in range(width):
        pixel_place = start + (pixel * 3)

        blue =  message_data[pixel_place]
        green =  message_data[pixel_place + 1]
        red =  message_data[pixel_place + 2]    

        blue_bits = get_LSB(blue)
        message_bits = message_bits + blue_bits
        green_bits = get_LSB(green)
        message_bits = message_bits + green_bits
        red_bits = get_LSB(red)
        message_bits = message_bits + red_bits

        if len(message_bits) % 8 == 0:
            hidden_message = ""
            for i in range(0, len(message_bits), 8):
                byte_bit = message_bits[i:i + 8]
                byte_value = int(byte_bit, 2)
                letter = chr(byte_value)
                hidden_message += letter

            if "12end34" in hidden_message:
                final_message = hidden_message.replace(end_message, "")
                print("The hidden message is: ", final_message)
                exit()