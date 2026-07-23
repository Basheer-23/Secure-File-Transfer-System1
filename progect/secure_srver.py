import socket  # Importing the socket module for network communication
from Crypto.Cipher import ChaCha20  # Importing the ChaCha20 cipher for encryption
from Crypto.Random import get_random_bytes  # Importing a function to generate random bytes
import hashlib  # Importing hashlib for generating SHA256 hash

# Creating a socket for the secure server
secure_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # Create a TCP socket
secure_socket.bind(('localhost', 5555))  # Bind the server to localhost and port 5555
secure_socket.listen()  # Start listening for incoming connections
print("Secure Server running on port 5555")

# List of available files to send
files = ["file1.txt", "file2.txt", "file3.txt"]  # Example filenames available on the server

while True:
    print("Waiting for secure connections...")
    client_socket, _ = secure_socket.accept()  # Accept a new connection from a client
    print("Secure client connected")

    # Send the list of available files to the client
    client_socket.sendall("\n".join(files).encode())  # Send file list encoded as bytes

    # Receive the requested filename from the client
    file_name = client_socket.recv(1024).decode().strip()  # Decode and strip the filename
    if file_name in files:  # Check if the requested file exists in the list
        file_data = f"Contents of {file_name}".encode()  # Simulate the file's content

        # Generate a key and nonce for encryption using get_random_bytes
        key = get_random_bytes(32)  # Generate a 32-byte key for ChaCha20
        nonce = get_random_bytes(12)  # Generate a 12-byte nonce for ChaCha20
        cipher = ChaCha20.new(key=key, nonce=nonce)  # Initialize the ChaCha20 cipher

        # Encrypt the file data
        encrypted_data = cipher.encrypt(file_data)  # Encrypt the data using ChaCha20

        # Compute the SHA256 hash of the original file data
        file_hash = hashlib.sha256(file_data).hexdigest()  # Generate hash as a hexadecimal string

        # Send the total length of nonce, key, and encrypted data
        total_data_length = len(nonce) + len(key) + len(encrypted_data)  # Calculate total length
        client_socket.sendall(total_data_length.to_bytes(4, 'big'))  # Send length as 4 bytes

        # Send nonce, key, and encrypted data
        client_socket.sendall(nonce + key + encrypted_data)  # Send all encryption components

        # Send the hash
        client_socket.sendall(file_hash.encode())  # Send the hash encoded as bytes

        print(f"Encrypted file '{file_name}' and its hash sent successfully.")  # Log success
    else:
        # Send an error message if the file does not exist
        client_socket.sendall(b"Error: File not found.")  # Send an error message

    client_socket.close()  # Close the connection with the client
