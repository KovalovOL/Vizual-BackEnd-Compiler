import pathlib
import uuid
import tempfile
import os
import shutil
import docker
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import yaml
import time

BASE_DIR = pathlib.Path(__file__).parent
app = FastAPI(title="YAML-to-Docker Compiler")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Docker клієнт
docker_client = docker.from_env()

def compile_yaml_to_docker(yaml_content: bytes, flow_id: str):
    """Компілює YAML в Docker контейнер, повертає порт"""
    # 1. Створюємо тимчасову папку
    temp_dir = tempfile.mkdtemp(prefix=f"flow_{flow_id}_")
    
    try:
        # 2. Зберігаємо YAML файл
        yaml_path = os.path.join(temp_dir, "flow.yaml")
        with open(yaml_path, 'wb') as f:
            f.write(yaml_content)
        
        # 3. Викликаємо ваш компілятор НА ПРЯМУЮ з локального файлу
        # НЕ копіюємо весь app код!
        from app.utils.loader import load_flow
        from app.execution.builder import build_execution_model
        from app.codegen.fastapi import FastAPIGenerator
        
        flow = load_flow(yaml_path)
        exec_model = build_execution_model(flow)
        generator = FastAPIGenerator()
        code = generator.generate(exec_model)
        
        # 4. Створюємо папку output з готовим кодом
        output_dir = os.path.join(temp_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        
        # Зберігаємо main.py
        main_py_path = os.path.join(output_dir, "main.py")
        with open(main_py_path, 'w') as f:
            f.write(code)
        
        # ФІКС: Змінюємо імпорт в згенерованому коді
        with open(main_py_path, 'r') as f:
            main_content = f.read()
        
        # Замінюємо "from output.db_ops" на "from db_ops"
        main_content = main_content.replace("from output.db_ops", "from db_ops")
        
        with open(main_py_path, 'w') as f:
            f.write(main_content)
        
        # Копіюємо db_ops.py з вашої папки output
        source_db_ops = BASE_DIR.parent / "output" / "db_ops.py"
        shutil.copy(source_db_ops, os.path.join(output_dir, "db_ops.py"))

        # 5. Копіюємо requirements.txt з кореня проекту
        source_req = BASE_DIR.parent / "requirements.txt"
        if source_req.exists():
            shutil.copy(source_req, temp_dir)
        else:
            # Створюємо мінімальний requirements.txt
            with open(os.path.join(temp_dir, "requirements.txt"), 'w') as f:
                f.write("fastapi\nuvicorn[standard]\nsqlite3\n")
        
        # 6. Створюємо правильний Dockerfile
        dockerfile_content = """FROM python:3.13-slim

WORKDIR /app

# Копіюємо requirements та встановлюємо залежності
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь код проекту
COPY output/ .

# Перейменовуємо main.py для FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
        dockerfile_path = os.path.join(temp_dir, "Dockerfile")
        with open(dockerfile_path, 'w') as f:
            f.write(dockerfile_content)
        
        # 7. Білдимо Docker образ
        image_name = f"flow-{flow_id}"
        print(f"Building Docker image {image_name}...")
        
        image, build_logs = docker_client.images.build(
            path=temp_dir,
            tag=image_name,
            rm=True
        )
        
        # 8. Знаходимо вільний порт
        import socket
        sock = socket.socket()
        sock.bind(('', 0))
        free_port = sock.getsockname()[1]
        sock.close()
        
        # 9. Запускаємо контейнер
        container = docker_client.containers.run(
            image_name,
            detach=True,
            ports={'8000/tcp': free_port},
            name=f"flow-{flow_id}"
        )
        
        return free_port, container.id, temp_dir
        
    except Exception as e:
        # Очищаємо при помилці
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
        raise e

@app.post("/", response_class=RedirectResponse)
async def compile_and_redirect(file: UploadFile):
    """Завантажити YAML і одразу перенаправити на /docs згенерованого сервісу"""
    try:
        # 1. Читаємо YAML
        content = await file.read()
        
        # 2. Генеруємо ID
        flow_id = str(uuid.uuid4())
        
        # 3. Компілюємо та запускаємо контейнер
        port, container_id, temp_dir = compile_yaml_to_docker(content, flow_id)
        
        # 4. Чекаємо, поки сервіс запуститься
        print(f"Waiting for service to start on port {port}...")
        for i in range(30):  # 30 спроб по 1 секунді
            try:
                import requests
                response = requests.get(f"http://localhost:{port}/docs", timeout=2)
                if response.status_code == 200:
                    print(f"Service started successfully after {i+1} seconds")
                    # Перенаправляємо на /docs
                    return RedirectResponse(url=f"http://localhost:{port}/docs")
            except:
                pass
            time.sleep(1)
        
        # Якщо не запустився за 30 секунд, все одно перенаправляємо
        print(f"Service might be slow to start, redirecting anyway...")
        return RedirectResponse(url=f"http://localhost:{port}/docs")
        
    except docker.errors.DockerException as e:
        raise HTTPException(status_code=500, detail=f"Docker error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/compile-and-run")
async def compile_and_run_api(file: UploadFile):
    """API версія (повертає JSON)"""
    try:
        content = await file.read()
        flow_id = str(uuid.uuid4())
        port, container_id, temp_dir = compile_yaml_to_docker(content, flow_id)
        
        # Отримуємо назву flow з YAML
        flow_name = "Unnamed"
        try:
            import yaml
            flow_name = yaml.safe_load(content.decode('utf-8')).get('flow', {}).get('name', 'Unnamed')
        except:
            pass
        
        return JSONResponse({
            "flow_id": flow_id,
            "flow_name": flow_name,
            "container_id": container_id,
            "status": "running",
            "url": f"http://localhost:{port}",
            "docs_url": f"http://localhost:{port}/docs",
            "openapi_json": f"http://localhost:{port}/openapi.json",
            "port": port
        })
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/flows")
async def list_flows():
    """Список усіх запущених flow"""
    try:
        result = []
        containers_list = docker_client.containers.list(all=True)
        
        for container in containers_list:
            if container.name.startswith("flow-"):
                port_info = container.attrs['NetworkSettings']['Ports']
                port = None
                if '8000/tcp' in port_info and port_info['8000/tcp']:
                    port = port_info['8000/tcp'][0]['HostPort']
                
                result.append({
                    "container_id": container.id[:12],
                    "container_name": container.name,
                    "status": container.status,
                    "port": port,
                    "url": f"http://localhost:{port}" if port else None,
                    "docs_url": f"http://localhost:{port}/docs" if port else None
                })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/cleanup")
async def cleanup_all():
    """Очистити всі контейнери"""
    try:
        removed = []
        containers_list = docker_client.containers.list(all=True)
        
        for container in containers_list:
            if container.name.startswith("flow-"):
                container.stop()
                container.remove()
                removed.append(container.name)
                
                try:
                    image_name = f"flow-{container.name.replace('flow-', '')}"
                    docker_client.images.remove(image=image_name, force=True)
                except:
                    pass
        
        return {
            "status": "cleaned",
            "removed_containers": removed
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)