import socket
import json
import time
import xmlrpc.client
import grpc
import os

# Import file hasil generate gRPC (pastikan file ini ada di folder yang sama)
try:
    import processor_pb2
    import processor_pb2_grpc
except ImportError:
    print("Peringatan: File gRPC tidak ditemukan. Menu gRPC tidak akan berfungsi.")
    print("Jalankan: python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. processor.proto")

# --- KONFIGURASI ---
TOKEN_BENAR = "PROYEK_TRPL_2024"
TOKEN_SALAH = "TOKEN_ABAL_ABAL"
FILE_CONTOH = "test.jpg" # Pastikan file ini ada

# Buat file dummy jika belum ada
if not os.path.exists(FILE_CONTOH):
    with open(FILE_CONTOH, "wb") as f:
        f.write(b"ini adalah data gambar dummy trpl undiksha")

# ==========================================
# 1. CLIENT TRADITIONAL RPC (SOCKET)
# ==========================================
# Di dalam file super_client.py bagian socket:
def run_socket_client(use_correct_token=True, value=1):
    print("\n--- Menjalankan Socket Client ---")
    host = '127.0.0.1'
    port = 12345  # <--- GANTI INI JADI 12345 sesuai terminalmu
    
    token = TOKEN_BENAR if use_correct_token else TOKEN_SALAH
    
    # Request format JSON
    request_data = {
        "action": "increment",
        "token": token,
        "value": value
    }
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((host, port))
            s.sendall(json.dumps(request_data).encode('utf-8'))
            response = s.recv(1024).decode('utf-8')
            print(f"Response Server: {response}")
    except ConnectionRefusedError:
        print("Gagal terhubung ke Server Socket. Pastikan server sudah jalan.")

# ==========================================
# 2. CLIENT XML-RPC
# ==========================================
def run_xmlrpc_client():
    print("\n--- Menjalankan XML-RPC Client ---")
    proxy = xmlrpc.client.ServerProxy("http://localhost:8000/")
    
    # A. Test Auth (Token Salah)
    print("1. Test Auth Skenario (Token Salah):")
    response = proxy.update_counter(TOKEN_SALAH, 5)
    print(f"   Response: {response}")
    
    # B. Test Counter (Token Benar)
    print("\n2. Test Counter Skenario (Sukses):")
    response = proxy.update_counter(TOKEN_BENAR, 10)
    print(f"   Response: {response}")
    
    # C. Test Error Handling (Input Salah)
    print("\n3. Test Error Handling Skenario (Input Negatif):")
    response = proxy.update_counter(TOKEN_BENAR, -5)
    print(f"   Response: {response}")

    # D. Test Upload File
    print("\n4. Test Upload File Skenario:")
    with open(FILE_CONTOH, "rb") as f:
        file_data = xmlrpc.client.Binary(f.read())
        response = proxy.upload_media(TOKEN_BENAR, FILE_CONTOH, file_data)
        print(f"   Metadata Received: {response}")


# ==========================================
# 3. CLIENT gRPC
# ==========================================
def run_grpc_client():
    print("\n--- Menjalankan gRPC Client ---")
    if 'processor_pb2_grpc' not in globals():
        print("gRPC library tidak terload. Skip.")
        return

    with grpc.insecure_channel('localhost:50052') as channel:
        stub = processor_pb2_grpc.TaskServiceStub(channel)
        
        # A. Test Counter (Sukses)
        print("1. Test Counter Skenario (Sukses):")
        try:
            response = stub.IncrementCounter(processor_pb2.CounterRequest(
                token=TOKEN_BENAR,
                increment_value=10
            ))
            print(f"   Current Counter: {response.current_value}, Status: {response.status}")
        except grpc.RpcError as e:
            print(f"   Error: {e.details()}")

        # B. Test Auth (Token Salah)
        print("\n2. Test Auth Skenario (Token Salah):")
        try:
            stub.IncrementCounter(processor_pb2.CounterRequest(
                token=TOKEN_SALAH,
                increment_value=10
            ))
        except grpc.RpcError as e:
            # Ini kriteria penilaian: mengembalikan kode spesifik (UNAUTHENTICATED)
            print(f"   Error Tertangkap (Bagus!): {e.code()} - {e.details()}")

        # C. Test Error Handling (Input Salah)
        print("\n3. Test Error Handling Skenario (Input 0):")
        try:
            stub.IncrementCounter(processor_pb2.CounterRequest(
                token=TOKEN_BENAR,
                increment_value=0
            ))
        except grpc.RpcError as e:
            # Kode spesifik: INVALID_ARGUMENT
            print(f"   Error Tertangkap (Bagus!): {e.code()} - {e.details()}")

        # D. Test Upload File
        print("\n4. Test Upload File Skenario:")
        with open(FILE_CONTOH, "rb") as f:
            media_content = f.read()
            
        try:
            metadata = stub.UploadFile(processor_pb2.FileRequest(
                token=TOKEN_BENAR,
                file_name=FILE_CONTOH,
                file_content=media_content
            ))
            print(f"   Metadata: Name={metadata.name}, Size={metadata.size}, Ext={metadata.extension}")
        except grpc.RpcError as e:
            print(f"   Error Upload: {e.details()}")

# ==========================================
# MAIN MENU
# ==========================================
if __name__ == '__main__':
    while True:
        print("\n========== MENU DEMO RPC TRPL ==========")
        print("1. Jalankan Demo Traditional RPC (Socket)")
        print("2. Jalankan Demo XML-RPC (Lengkap 4 Fitur)")
        print("3. Jalankan Demo gRPC (Lengkap 4 Fitur)")
        print("0. Keluar")
        print("========================================")
        
        pilihan = input("Pilih menu (0-3): ")
        
        if pilihan == '1':
            # Untuk socket kita demo auth & counter saja karena upload file via socket murni agak kompleks strukturnya
            print("\n--- Sub-Menu Socket ---")
            print("a. Increment Sukses (Token Benar)")
            print("b. Increment Gagal (Token Salah)")
            sub_pilih = input("Pilih (a/b): ")
            if sub_pilih == 'a':
                run_socket_client(use_correct_token=True, value=1)
            else:
                run_socket_client(use_correct_token=False, value=1)
                
        elif pilihan == '2':
            run_xmlrpc_client()
        elif pilihan == '3':
            run_grpc_client()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid.")
        
        time.sleep(1) # Delay biar enak dibaca