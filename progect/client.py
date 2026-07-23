import socket  # Importing the socket module for network communication
from Crypto.Cipher import ChaCha20  # Importing the ChaCha20 cipher for encryption
import hashlib  # Importing hashlib for generating SHA256 hash

# Choose the type of server (secure or insecure)
choice = input("Choose server type (secure/insecure): ").strip().lower()  # User selects server type
secure = choice == "secure"  # Check if the choice is "secure"
port = 5555 if secure else 4444  # Set port number based on server type

# Set up the connection to the server
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # Create a TCP socket
client_socket.connect(('localhost', port))  # Connect to the server at localhost and the selected port
print(f"Connected to {'Secure' if secure else 'Insecure'} Server on port {port}")  # Print the connection status

# Receive the list of available files from the server
files = client_socket.recv(1024).decode()  # Receive the available file list and decode
print("Available files:\n" + files)  # Print the list of files

# Request the file to download from the server
file_name = input("Enter file name to download: ").strip()  # Ask user for the file name to download
client_socket.sendall(file_name.encode())  # Send the requested file name to the server

if secure:  # If the connection is secure, handle encryption and integrity verification
    # Receive the total size of the data expected
    data_length = int.from_bytes(client_socket.recv(4), 'big')  # Receive the length of the data as an integer
    print(f"Expected data length: {data_length} bytes")  # Print expected data size

    data = client_socket.recv(data_length)  # Receive the encrypted data
    if len(data) != data_length:  # Check if the received data matches the expected length
        print(f"Error: Received {len(data)} bytes, expected {data_length} bytes.")
    else:
        # Decrypt the received data using ChaCha20
        nonce, key, encrypted_data = data[:12], data[12:44], data[44:]  # Extract the nonce, key, and encrypted data
        print(f"Received: nonce={nonce.hex()}, key={key.hex()}, encrypted_data={encrypted_data.hex()}")  # Print details of received data
        
        cipher = ChaCha20.new(key=key, nonce=nonce)  # Create a new ChaCha20 cipher with the given key and nonce
        decrypted_data = cipher.decrypt(encrypted_data)  # Decrypt the data using the cipher
        
        try:
            # Try to decode the decrypted data as UTF-8 text
            file_contents = decrypted_data.decode('utf-8', errors='replace')
            print(f"Decrypted contents of '{file_name}':\n{file_contents}")
        except UnicodeDecodeError:  # If decoding fails, print an error
            print("Error: Failed to decode decrypted data. Data may not be valid text.")
        
        # Verify the integrity of the file
        received_hash = client_socket.recv(64).decode()  # Receive the expected hash
        print(f"Expected hash: {received_hash}")  # Print the expected hash
        calculated_hash = hashlib.sha256(decrypted_data).hexdigest()  # Calculate the hash of the decrypted data
        
        # Compare the received hash with the calculated hash
        if received_hash == calculated_hash:
            print("File integrity verified successfully.")  # Print success if hashes match
        else:
            print("File integrity verification failed!")  # Print failure if hashes do not match
else:  # If the connection is insecure, handle plaintext file data
    # Receive the data in plaintext
    received_data = client_socket.recv(2048).decode()  # Receive the data and decode
    
    if "\n" in received_data:  # Check if the data contains a newline (separating content and hash)
        file_contents, received_hash = received_data.rsplit("\n", 1)  # Split file content and hash
        print(f"Contents of '{file_name}':\n{file_contents}")  # Print the file contents
        
        # Verify the integrity of the file by comparing the hashes
        calculated_hash = hashlib.sha256(file_contents.encode()).hexdigest()  # Calculate the hash of the file contents
        if received_hash == calculated_hash:  # Compare the received and calculated hash
            print("File integrity verified successfully.")  # Print success if hashes match
        else:
            print("File integrity verification failed!")  # Print failure if hashes do not match
    else:  # If the data format is not as expected, print an error
        print("Error: Received data is not in the expected format (missing hash).")

# Close the connection to the server
client_socket.close()  # Close the client socket
