from xmlrpc.server import SimpleXMLRPCServer
import base64

counter = 0
VALID_TOKEN = "PROYEK_TRPL_2024"

def check_token(token):
    return token == VALID_TOKEN

def update_counter(token, value):
    global counter
    if not check_token(token):
        return {"error": "Token Tidak Valid"}
    
    if not isinstance(value, int) or value <= 0:
        return {"error": "Parameter harus angka positif"}
    
    counter += value
    return {"status": "success", "current_counter": counter}

def upload_media(token, filename, file_data_base64):
    if not check_token(token):
        return {"error": "Token Tidak Valid"}
    
    # Decode data
    file_data = base64.b64decode(file_data_base64.data)
    size_kb = len(file_data) / 1024
    
    return {
        "filename": filename,
        "size": f"{size_kb:.2f} KB",
        "type": filename.split('.')[-1]
    }

server = SimpleXMLRPCServer(("localhost", 8000))
print("XML-RPC Server running on port 8000...")
server.register_function(update_counter, "update_counter")
server.register_function(upload_media, "upload_media")
server.serve_forever()