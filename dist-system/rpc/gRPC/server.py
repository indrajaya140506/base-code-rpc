import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))


import grpc
from concurrent import futures
import processor_pb2
import processor_pb2_grpc
import os

# State Global untuk Counter
class Database:
    counter = 0

VALID_TOKEN = "PROYEK_TRPL_2024" # Simulasi API Key/Token

class TaskServicer(processor_pb2_grpc.TaskServiceServicer):
    
    def validate_auth(self, token, context):
        if token != VALID_TOKEN:
            # Menggunakan abort agar langsung berhenti dan mengirim status UNAUTHENTICATED
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token tidak valid atau expired!")

    def IncrementCounter(self, request, context):
        # 1. Validasi Token
        if request.token != VALID_TOKEN:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token salah!")

        # 2. Error Handling (Parameter Validation)
        if request.increment_value <= 0:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Nilai increment harus lebih besar dari 0!")

        # 3. Update Counter
        Database.counter += request.increment_value
        print(f"[gRPC Log] Counter updated: {Database.counter}")
        
        return processor_pb2.CounterResponse(
            current_value=Database.counter,
            status="Sukses Update"
        )

    def UploadFile(self, request, context):
        # Validasi Token
        if request.token != VALID_TOKEN:
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token salah!")

        # 4. Ambil Metadata File (Tanpa simpan ke disk untuk efisiensi)
        size_bytes = len(request.file_content)
        size_kb = size_bytes / 1024
        ext = os.path.splitext(request.file_name)[1]

        print(f"[gRPC Log] File received: {request.file_name} ({size_kb:.2f} KB)")

        return processor_pb2.FileMetadata(
            name=request.file_name,
            size=f"{size_kb:.2f} KB",
            extension=ext,
            status="File Received & Processed"
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    processor_pb2_grpc.add_TaskServiceServicer_to_server(TaskServicer(), server)
    
    # MENGGUNAKAN PORT 50052 AGAR TIDAK BENTROK
    port = "50052"
    server.add_insecure_port(f'[::]:{port}')
    print(f"gRPC Server running on port {port}...")
    
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()