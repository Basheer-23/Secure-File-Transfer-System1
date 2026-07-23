import socket  # Importing the socket module for network communication
import hashlib  # Importing hashlib for generating SHA256 hash

# Creating a socket for the insecure server
insecure_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # Create a TCP socket
insecure_socket.bind(('localhost', 4444))  # Bind the server to localhost and port 4444
insecure_socket.listen()  # Start listening for incoming connections
print("Insecure Server running on port 4444")

# List of available files to send
files = ["file1.txt", "file2.txt", "file3.txt"]  # Example filenames available on the server

while True:
    print("Waiting for insecure connections...")
    client_socket, _ = insecure_socket.accept()  # Accept a new connection from a client
    print("Insecure client connected")

    # Send the list of available files to the client
    client_socket.sendall("\n".join(files).encode())  # Send file list encoded as bytes

    # Receive the requested filename from the client
    file_name = client_socket.recv(1024).decode().strip()  # Decode and strip the filename
    if file_name in files:  # Check if the requested file exists in the list
        file_data = f"Contents of {file_name}".encode()  # Simulate the file's content

        # Compute the SHA256 hash of the file data
        file_hash = hashlib.sha256(file_data).hexdigest()  # Generate hash as a hexadecimal string

        # Send the file contents and hash separated by a newline
        client_socket.sendall(file_data + b"\n" + file_hash.encode())  # Send the data and hash

        print(f"Plain file '{file_name}' and its hash sent successfully.")  # Log success
    else:
        # Send an error message if the file does not exist
        client_socket.sendall(b"Error: File not found.")  # Send an error message

    client_socket.close()  # Close the connection with the client
