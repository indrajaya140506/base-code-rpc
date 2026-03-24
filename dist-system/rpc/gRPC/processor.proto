syntax = "proto3";

package processor;

service TaskService {
  // Fitur 1: Counter
  rpc IncrementCounter (CounterRequest) returns (CounterResponse);
  
  // Fitur 4: File Transfer (Image/Video)
  rpc UploadFile (FileRequest) returns (FileMetadata);
}

message CounterRequest {
  string token = 1; // Fitur 3: Auth
  int32 increment_value = 2;
}

message CounterResponse {
  int32 current_value = 1;
  string status = 2;
}

message FileRequest {
  string token = 1;
  string file_name = 2;
  bytes file_content = 3;
}

message FileMetadata {
  string name = 1;
  string size = 2;
  string extension = 3;
  string status = 4;
}