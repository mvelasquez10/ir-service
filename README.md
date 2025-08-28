
# IRService

This project is the main service for the internal IR system

## Requirements

- Python 3.4+
- Docker, docker-compose
- OpenSSL

## Installation

Create a .env file and set the following variables
```bash
MONGO_VOLUME={path-to-local-folder}              
RABBITMQ_VOLUME={path-to-local-folder}     
IRSERVICE_VOLUME={path-to-service-local-folder}  
IRAGENT_TRAX_VOLUME={path-to-service-local-folder}
IRAGENT_TC_VOLUME={path-to-service-local-folder}
```

Generate a python virtual env and activate it
```bash
python -m venv venv & ./.venv/Scripts/activate
```

Install requeriments
```bash
  pip install .
  pip install -r ir_service/requirements.txt
  pip install -r ir_agent_trax/requirements.txt
  pip install -r ir_agent_tc/requirementes.txt
```

Compile protobuf file (ON THE ROOT LEVEL)
```bash
   python -m grpc_tools.protoc --proto_path=. --python_out=. --grpc_python_out=. ./ir_entities/ir_proto.proto
```
    
## Usage/Examples
To set up the project, you must first have the password value and run the following command to decrypt the env file in each specific service environment folder (ir_service, ir_agent_trax):
```bash
openssl enc -aes-256-cbc -d -in {path_to_environment_folder}/env.enc -out {path_to_environment_folder}/.env -pass pass:'{password}'
```

Build docker images
```bash
docker-compose build
```

Run the docker images
```bash
docker-compose -p ir-service-cluster up -d
```

Check service is up
```bash
curl http://127.0.0.1:5000/health
```

## Local debugging
On vscode add the file .vscode/launch.json with the content
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python Debugger: ir_service",
            "type": "debugpy",
            "request": "launch",
            "program": "./ir_service/startup.py",
            "console": "integratedTerminal",
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        },
        {
            "name": "Python Debugger: ir_agent_trax",
            "type": "debugpy",
            "request": "launch",
            "program": "./ir_agent_trax/startup.py",
            "console": "integratedTerminal",
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        },
        {
            "name": "Python Debugger: ir_agent_tc",
            "type": "debugpy",
            "request": "launch",
            "program": "./ir_agent_tc/startup.py",
            "console": "integratedTerminal",
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        }
    ]
}
```

Override the connection for the mongo and rabbit configuration in the local machine environment
```ps
$env:QUART_MONGO_HOST='localhost'
$env:QUART_RABBIT_HOST='localhost'
$env:QUART_TC_IR_SERVICE_HOST='localhost'
```

## OpenSSL
If a change is made to the .env file, it needs to be re-encrypted with the command:
```bash
openssl enc -aes-256-cbc -in {path_to_environment_folder}/.env -out {path_to_environment_folder}/env.enc -pass pass:'{password}'
```